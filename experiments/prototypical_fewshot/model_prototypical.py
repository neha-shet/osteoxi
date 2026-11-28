"""
OsteoXAI — Prototypical Few-Shot Metric Embedding & Radiomics Fusion Head
Experimental Branch (Phase 39 / Track 2)

Fuses:
  - 1,280D deep visual representations from frozen EfficientNet-B0 backbone
  - 26D musculoskeletal oncology radiomics descriptors (Haralick GLCM, geometry, bone mineralization)
Projects fused representations to a 128D L2-normalized hypersphere with class/subtype-aware prototype centroids.

Strict Research Firewall:
  - Zero modification to production weights.
  - Zero access to locked test splits.
"""

from typing import Dict, Optional, Tuple, Union
import math
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class PrototypicalFusionHead(nn.Module):
    """
    Subtype-Aware Prototypical Metric Network with Multimodal Radiomics Fusion.
    
    Architecture:
      Visual Stream:    1280D -> Linear(256) -> BN -> ReLU -> Dropout -> Linear(128)
      Radiomics Stream:   26D -> Linear(64)  -> BN -> ReLU -> Dropout -> Linear(32)
      Metric Fusion:     160D -> Linear(128) -> BN -> L2-Normalize
      Prototypes:       5 Subtypes [Normal, Benign, Osteosarcoma, Ewing, Chondrosarcoma]
      3-Class Readout:  Malignant Logit = tau * logsumexp([OS_logit/tau, EW_logit/tau, CS_logit/tau])
    """

    def __init__(
        self,
        visual_dim: int = 1280,
        radiomic_dim: int = 26,
        embed_dim: int = 128,
        num_subtypes: int = 5,
        num_classes: int = 3,
        dropout: float = 0.20,
        init_scale: float = 20.0,
        learnable_scale: bool = True,
        tau_pool: float = 1.0
    ) -> None:
        super().__init__()
        self.visual_dim = visual_dim
        self.radiomic_dim = radiomic_dim
        self.embed_dim = embed_dim
        self.num_subtypes = num_subtypes
        self.num_classes = num_classes
        self.tau_pool = tau_pool

        # 1. Visual Feature Projection Stream
        self.visual_encoder = nn.Sequential(
            nn.Linear(visual_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(inplace=True),
            nn.Dropout(p=dropout),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(inplace=True)
        )

        # 2. Radiomic Feature Projection Stream
        self.radiomic_encoder = nn.Sequential(
            nn.Linear(radiomic_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(inplace=True),
            nn.Dropout(p=dropout * 0.5),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(inplace=True)
        )

        # 3. Multimodal Metric Fusion Layer
        self.metric_projector = nn.Sequential(
            nn.Linear(128 + 32, embed_dim),
            nn.BatchNorm1d(embed_dim)
        )

        # 4. Metric Prototypes (L2-normalized centroids in embedding space)
        # 0: Normal, 1: Benign, 2: Osteosarcoma, 3: Ewing's Sarcoma, 4: Chondrosarcoma
        self.prototypes = nn.Parameter(torch.empty(num_subtypes, embed_dim))
        nn.init.orthogonal_(self.prototypes)

        # 5. Inverse Temperature Scale Parameter
        if learnable_scale:
            self.log_scale = nn.Parameter(torch.tensor(math.log(init_scale), dtype=torch.float32))
        else:
            self.register_buffer("log_scale", torch.tensor(math.log(init_scale), dtype=torch.float32))

    @property
    def scale(self) -> torch.Tensor:
        return torch.exp(torch.clamp(self.log_scale, max=math.log(100.0), min=math.log(2.0)))

    def encode(self, visual_x: torch.Tensor, radiomic_x: torch.Tensor) -> torch.Tensor:
        """Projects deep visual and radiomic descriptors to L2-normalized metric embedding."""
        v_emb = self.visual_encoder(visual_x)
        r_emb = self.radiomic_encoder(radiomic_x)
        fused = torch.cat([v_emb, r_emb], dim=-1)
        metric_emb = self.metric_projector(fused)
        return F.normalize(metric_emb, p=2, dim=-1)

    def forward(
        self,
        visual_x: torch.Tensor,
        radiomic_x: torch.Tensor,
        return_subtype_logits: bool = False
    ) -> Union[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
        """
        Forward pass computing 3-class calibrated logits via subtype prototype similarity.
        """
        z = self.encode(visual_x, radiomic_x)
        norm_prototypes = F.normalize(self.prototypes, p=2, dim=-1)

        # Cosine similarity matrix: (Batch, NumSubtypes)
        cosine_sim = F.linear(z, norm_prototypes)
        s = self.scale
        subtype_logits = s * cosine_sim

        # Subtype mapping:
        # Subtype 0 -> NORMAL (class 0)
        # Subtype 1 -> BENIGN (class 1)
        # Subtypes 2, 3, 4 -> MALIGNANT (class 2) [OS, Ewing, Chondro]
        logit_norm = subtype_logits[:, 0:1]
        logit_ben = subtype_logits[:, 1:2]
        
        # Soft-max pooling (LogSumExp) over malignant subtypes preserves rare-class sensitivity
        mal_subtypes = subtype_logits[:, 2:]
        logit_mal = self.tau_pool * torch.logsumexp(mal_subtypes / self.tau_pool, dim=-1, keepdim=True)

        logits_3c = torch.cat([logit_norm, logit_ben, logit_mal], dim=-1)

        if return_subtype_logits:
            return logits_3c, subtype_logits
        return logits_3c

    def update_prototypes_from_support(
        self,
        support_z: torch.Tensor,
        support_subtypes: torch.Tensor,
        momentum: float = 0.90
    ) -> None:
        """Moving-average update of prototypes using batch support centroids."""
        with torch.no_grad():
            for c in range(self.num_subtypes):
                mask = (support_subtypes == c)
                if torch.any(mask):
                    cluster_mean = support_z[mask].mean(dim=0)
                    norm_cluster = F.normalize(cluster_mean, p=2, dim=0)
                    self.prototypes[c] = momentum * self.prototypes[c] + (1.0 - momentum) * norm_cluster
                    self.prototypes[c] = F.normalize(self.prototypes[c], p=2, dim=0)


class SubtypePrototypicalLoss(nn.Module):
    """
    Dual-Supervision Prototypical Loss:
    1. Primary 3-Class Cross-Entropy Loss with Rare-Class Focal/Cost-Sensitive Weighting.
    2. Auxiliary 5-Subtype Metric Margin Loss repelling rare malignant prototypes from benign lesions.
    """

    def __init__(
        self,
        class_weights_3c: Optional[torch.Tensor] = None,
        subtype_weights_5c: Optional[torch.Tensor] = None,
        alpha_subtype: float = 0.30,
        margin_separation: float = 0.25
    ) -> None:
        super().__init__()
        self.class_weights_3c = class_weights_3c
        self.subtype_weights_5c = subtype_weights_5c
        self.alpha_subtype = alpha_subtype
        self.margin_separation = margin_separation

    def forward(
        self,
        logits_3c: torch.Tensor,
        subtype_logits: torch.Tensor,
        target_3c: torch.Tensor,
        target_5c: torch.Tensor,
        prototypes: torch.Tensor
    ) -> Tuple[torch.Tensor, Dict[str, float]]:
        # 1. 3-Class Cross-Entropy
        loss_3c = F.cross_entropy(logits_3c, target_3c, weight=self.class_weights_3c)

        # 2. 5-Subtype Cross-Entropy
        loss_5c = F.cross_entropy(subtype_logits, target_5c, weight=self.subtype_weights_5c)

        # 3. Prototype Inter-Class Separation Penalty
        norm_p = F.normalize(prototypes, p=2, dim=-1)
        sim_ben_ew = torch.dot(norm_p[1], norm_p[3])
        sim_ben_cs = torch.dot(norm_p[1], norm_p[4])
        sim_ben_os = torch.dot(norm_p[1], norm_p[2])
        
        penalty_separation = (
            F.relu(sim_ben_ew - self.margin_separation) +
            F.relu(sim_ben_cs - self.margin_separation) +
            F.relu(sim_ben_os - self.margin_separation)
        )

        total_loss = loss_3c + self.alpha_subtype * loss_5c + 0.10 * penalty_separation

        metrics = {
            "loss_total": float(total_loss.item()),
            "loss_3c": float(loss_3c.item()),
            "loss_5c": float(loss_5c.item()),
            "separation_penalty": float(penalty_separation.item()),
            "sim_benign_ewing": float(sim_ben_ew.item()),
            "sim_benign_chondro": float(sim_ben_cs.item())
        }
        return total_loss, metrics
