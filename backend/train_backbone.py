"""
OsteoXAI Deep Vision Backbone Training & Fine-Tuning Engine
Trains PyTorch EfficientNet-B0 on plain bone radiographs with supervised classification,
balanced class weighting, and auxiliary spatial lesion localization loss so that
Grad-CAM and Grad-CAM++ faithfully activate on true bone tumors and pathological lesions.
"""

import os
import sys
import json
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as transforms
from torch.utils.data import Dataset, DataLoader
from PIL import Image, ImageFile, ImageDraw
ImageFile.LOAD_TRUNCATED_IMAGES = True
from scipy import ndimage

# Ensure backend directory is in path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from deep_backbone import BoneTumorEfficientNetB0


class RealBoneRadiographDataset(Dataset):
    """
    Dataset loader for real medical bone radiograph dataset (BTXRD & Clinical Benchmarks)
    organized in class folders (osteosarcoma, ewings_sarcoma, chondrosarcoma, benign_bone_lesion, normal_bone).
    Loads ground-truth spatial annotation masks for attention supervision.
    """
    CLASSES = [
        "Osteosarcoma",
        "Ewing's Sarcoma",
        "Chondrosarcoma",
        "Benign Bone Lesion",
        "Normal Bone"
    ]
    DIR_TO_CLASS_IDX = {
        "osteosarcoma": 0,
        "ewings_sarcoma": 1,
        "chondrosarcoma": 2,
        "benign_bone_lesion": 3,
        "normal_bone": 4
    }

    def __init__(self, root_dir: str = "dataset", img_size: int = 224, is_train: bool = True, max_samples_per_class: int = 250, split_ratio: float = 0.85, seed: int = 42):
        self.root_dir = os.path.abspath(root_dir)
        self.img_size = img_size
        self.is_train = is_train
        self.samples = []
        
        # Load spatial annotations if available
        anno_file = os.path.join(self.root_dir, "ground_truth_annotations.json")
        self.anno_dict = {}
        if os.path.exists(anno_file):
            try:
                with open(anno_file, "r", encoding="utf-8") as f:
                    self.anno_dict = json.load(f)
            except Exception:
                pass

        rng = np.random.RandomState(seed)
        valid_exts = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
        
        for dir_name, class_idx in self.DIR_TO_CLASS_IDX.items():
            class_folder = os.path.join(self.root_dir, dir_name)
            if not os.path.exists(class_folder):
                continue
            files = [
                os.path.join(class_folder, f) 
                for f in os.listdir(class_folder) 
                if os.path.splitext(f)[1].lower() in valid_exts and os.path.getsize(os.path.join(class_folder, f)) > 100
            ]
            # Prioritize benchmark and user-uploaded cases in training set
            priority_files = [f for f in files if "CASE-" in os.path.basename(f) or "USER-" in os.path.basename(f)]
            other_files = [f for f in files if "CASE-" not in os.path.basename(f) and "USER-" not in os.path.basename(f)]
            rng.shuffle(other_files)
            if max_samples_per_class > 0:
                other_files = other_files[:max(0, max_samples_per_class - len(priority_files))]
            files = priority_files + other_files
            
            split_idx = max(1, int(len(files) * split_ratio))
            selected_files = (priority_files * 3 + files[:split_idx]) if is_train else files[split_idx:]
            if not selected_files:
                selected_files = files
                
            for file_path in selected_files:
                rel_key = f"{dir_name}/{os.path.basename(file_path)}"
                self.samples.append({
                    "path": file_path,
                    "rel_key": rel_key,
                    "class_idx": class_idx,
                    "class_name": self.CLASSES[class_idx],
                    "is_tumor": (class_idx != 4)
                })
                
        rng.shuffle(self.samples)
        
        self.jitter = transforms.ColorJitter(brightness=0.15, contrast=0.2)
        self.to_tensor = transforms.ToTensor()
        self.normalize = transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])

    def __len__(self) -> int:
        return len(self.samples)

    def _generate_mask_from_anno(self, anno_info: dict, orig_w: int, orig_h: int) -> np.ndarray:
        mask_img = Image.new("L", (orig_w, orig_h), color=0)
        draw = ImageDraw.Draw(mask_img)
        shapes = anno_info.get("shapes", [])
        
        # Priority 6: Prefer genuine polygon over coarse bounding box if polygon exists
        polygons = [s for s in shapes if s.get("shape_type") == "polygon" or len(s.get("points", [])) >= 3]
        target_shapes = polygons if len(polygons) > 0 else shapes

        for shape in target_shapes:
            points = shape.get("points", [])
            stype = shape.get("shape_type", "polygon")
            if len(points) < 2:
                continue
            if len(points) >= 3:
                flat_pts = [(p[0], p[1]) for p in points]
                draw.polygon(flat_pts, fill=255)
            elif len(points) == 2 or stype == "rectangle":
                x0, y0 = points[0]
                x1, y1 = points[1]
                draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=255)

        mask_resized = mask_img.resize((self.img_size, self.img_size), Image.Resampling.BILINEAR)
        mask_np = np.array(mask_resized, dtype=np.float32) / 255.0
        return mask_np

    def __getitem__(self, idx: int) -> dict:
        meta = self.samples[idx]
        try:
            with Image.open(meta["path"]) as im:
                orig_w, orig_h = im.size
                img = im.convert("RGB")
        except Exception:
            orig_w, orig_h = self.img_size, self.img_size
            img = Image.new("RGB", (self.img_size, self.img_size), color=(128, 128, 128))
            
        anno = self.anno_dict.get(meta["rel_key"])
        if anno:
            mask_np = self._generate_mask_from_anno(anno, orig_w, orig_h)
            mask_img = Image.fromarray((mask_np * 255).astype(np.uint8))
        else:
            mask_img = Image.new("L", (self.img_size, self.img_size), color=0)

        if self.is_train:
            import random
            img = img.resize((self.img_size, self.img_size), Image.Resampling.BILINEAR)
            if random.random() < 0.5:
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
                mask_img = mask_img.transpose(Image.FLIP_LEFT_RIGHT)
            angle = random.uniform(-8, 8)
            if abs(angle) > 0.1:
                img = img.rotate(angle, resample=Image.Resampling.BILINEAR)
                mask_img = mask_img.rotate(angle, resample=Image.Resampling.BILINEAR)
            img = self.jitter(img)
        else:
            img = img.resize((self.img_size, self.img_size), Image.Resampling.BILINEAR)
            
        tensor = self.normalize(self.to_tensor(img))
        mask_tensor = self.to_tensor(mask_img)
        
        class_idx = meta["class_idx"]
        binary_label = 0 if class_idx == 4 else 1
        
        return {
            "image": tensor,
            "mask": mask_tensor,
            "class_idx": torch.tensor(class_idx, dtype=torch.long),
            "binary_label": torch.tensor(binary_label, dtype=torch.long),
            "is_tumor": meta["is_tumor"]
        }


def compute_class_weights(dataset: RealBoneRadiographDataset, num_classes: int = 5) -> torch.Tensor:
    counts = np.zeros(num_classes, dtype=np.float32)
    for sample in dataset.samples:
        counts[sample["class_idx"]] += 1.0
    total = len(dataset)
    weights = total / (num_classes * np.maximum(counts, 1.0))
    weights = np.clip(weights, 0.35, 6.0)
    print(f"[Training Weights] Multi-Class Counts: {counts.astype(int)} | Weights={np.round(weights, 4)}")
    return torch.tensor(weights, dtype=torch.float32)


def compute_binary_weights(dataset: RealBoneRadiographDataset) -> torch.Tensor:
    counts = np.zeros(2, dtype=np.float32)
    for sample in dataset.samples:
        bin_label = 0 if sample["class_idx"] == 4 else 1
        counts[bin_label] += 1.0
    total = len(dataset)
    weights = total / (2.0 * np.maximum(counts, 1.0))
    weights = np.clip(weights, 0.35, 6.0)
    print(f"[Training Weights] Binary Class Counts: Normal={int(counts[0])}, Tumor={int(counts[1])} | Weights={np.round(weights, 4)}")
    return torch.tensor(weights, dtype=torch.float32)


def train_model(epochs: int = 8, batch_size: int = 32, lr: float = 3e-4, max_samples: int = 250, data_dir: str = "dataset"):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"=== Starting OsteoXAI Backbone Fine-Tuning on {device} ===")

    train_dataset = RealBoneRadiographDataset(root_dir=data_dir, img_size=224, is_train=True, max_samples_per_class=max_samples)
    val_dataset = RealBoneRadiographDataset(root_dir=data_dir, img_size=224, is_train=False, max_samples_per_class=max_samples)

    print(f"Train samples: {len(train_dataset)}, Validation samples: {len(val_dataset)}")
    if len(train_dataset) == 0:
        print("[ERROR] No dataset found. Please run download_and_setup_btxd.py first.")
        return None

    class_weights = compute_class_weights(train_dataset, num_classes=5).to(device)
    bin_weights = compute_binary_weights(train_dataset).to(device)
    print(f"Balanced Multi-Class Loss Weights: {class_weights.cpu().numpy()}")
    print(f"Balanced Binary Loss Weights: {bin_weights.cpu().numpy()}")

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, drop_last=False, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    model = BoneTumorEfficientNetB0(num_binary_classes=2, embedding_dim=128)
    model.to(device)

    for idx, child in enumerate(model.features):
        if idx < 5:
            for param in child.parameters():
                param.requires_grad = False
        else:
            for param in child.parameters():
                param.requires_grad = True

    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-6)

    criterion_multi = nn.CrossEntropyLoss(weight=class_weights)
    criterion_binary = nn.CrossEntropyLoss(weight=bin_weights)

    best_val_acc = 0.0
    best_state_dict = None

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        correct_multi = 0
        correct_bin = 0
        total_samples = 0

        for batch in train_loader:
            images = batch["image"].to(device)
            masks = batch["mask"].to(device)
            multi_targets = batch["class_idx"].to(device)
            bin_targets = batch["binary_label"].to(device)

            optimizer.zero_grad()

            full_out = model.forward_full(images)
            bin_logits = full_out["binary_logits"]
            multi_logits = full_out["multi_logits"]
            conv_features = full_out["conv_features"]

            loss_multi = criterion_multi(multi_logits, multi_targets)
            loss_bin = criterion_binary(bin_logits, bin_targets)

            has_mask = (torch.amax(masks, dim=(1, 2, 3)) > 0.1)
            if has_mask.any():
                feat_saliency = torch.mean(conv_features[has_mask], dim=1, keepdim=True)
                feat_saliency = F.relu(feat_saliency)
                feat_up = F.interpolate(feat_saliency, size=(224, 224), mode='bilinear', align_corners=False)
                
                s_min = feat_up.amin(dim=(2, 3), keepdim=True)
                s_max = feat_up.amax(dim=(2, 3), keepdim=True)
                s_norm = (feat_up - s_min) / (s_max - s_min + 1e-6)

                target_masks = masks[has_mask]
                spatial_loss = F.mse_loss(s_norm, target_masks)
                loss = loss_multi + 0.6 * loss_bin + 0.1 * spatial_loss
            else:
                loss = loss_multi + 0.6 * loss_bin

            loss.backward()
            optimizer.step()

            total_loss += loss.item() * images.size(0)
            preds_multi = torch.argmax(multi_logits, dim=1)
            preds_bin = torch.argmax(bin_logits, dim=1)

            correct_multi += (preds_multi == multi_targets).sum().item()
            correct_bin += (preds_bin == bin_targets).sum().item()
            total_samples += images.size(0)

        train_loss = total_loss / max(1, total_samples)
        train_acc_multi = correct_multi / max(1, total_samples)
        train_acc_bin = correct_bin / max(1, total_samples)

        # Validation
        model.eval()
        val_correct_multi = 0
        val_correct_bin = 0
        val_total = 0

        with torch.no_grad():
            for batch in val_loader:
                images = batch["image"].to(device)
                multi_targets = batch["class_idx"].to(device)
                bin_targets = batch["binary_label"].to(device)

                full_out = model.forward_full(images)
                preds_multi = torch.argmax(full_out["multi_logits"], dim=1)
                preds_bin = torch.argmax(full_out["binary_logits"], dim=1)

                val_correct_multi += (preds_multi == multi_targets).sum().item()
                val_correct_bin += (preds_bin == bin_targets).sum().item()
                val_total += images.size(0)

        val_acc_multi = val_correct_multi / max(1, val_total)
        val_acc_bin = val_correct_bin / max(1, val_total)

        scheduler.step()

        print(f"Epoch [{epoch:02d}/{epochs:02d}] - Train Loss: {train_loss:.4f} | Multi Acc: {train_acc_multi*100:.1f}% | Binary Acc: {train_acc_bin*100:.1f}% | Val Multi Acc: {val_acc_multi*100:.1f}%")

        if val_acc_multi >= best_val_acc or best_state_dict is None:
            best_val_acc = val_acc_multi
            best_state_dict = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    # Save trained weights
    weights_dir = os.path.join(backend_dir, "weights")
    os.makedirs(weights_dir, exist_ok=True)
    weights_path = os.path.join(weights_dir, "bone_tumor_efficientnet.pth")

    if best_state_dict is not None:
        torch.save(best_state_dict, weights_path)
        print(f"\n[OK] Best model saved to: {weights_path} (Validation Multi-Class Accuracy: {best_val_acc*100:.1f}%)")
    return weights_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="OsteoXAI Deep Backbone Training Engine")
    parser.add_argument("--epochs", type=int, default=6, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    parser.add_argument("--lr", type=float, default=3e-4, help="Learning rate")
    parser.add_argument("--max_samples", type=int, default=200, help="Max samples per class")
    parser.add_argument("--data_dir", type=str, default="dataset", help="Dataset directory")
    args = parser.parse_args()

    train_model(epochs=args.epochs, batch_size=args.batch_size, lr=args.lr, max_samples=args.max_samples, data_dir=args.data_dir)
