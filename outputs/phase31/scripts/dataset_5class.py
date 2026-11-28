"""
OsteoXAI Phase 31: 5-Class Radiograph Dataset Loader
Direct 5-class classification architecture:
  0 = NORMAL
  1 = BENIGN
  2 = OSTEOSARCOMA
  3 = EWING
  4 = CHONDROSARCOMA

Strictly returns:
  (image_tensor, class5_label, metadata_dict)
where class5_label is in {0, 1, 2, 3, 4}.
"""

import os
import sys
import pandas as pd
import numpy as np
import torch
from torch.utils.data import Dataset
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
import torchvision.transforms as T

scripts_dir = os.path.dirname(os.path.abspath(__file__))
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

from class_taxonomy import CLASS5_LABELS, CLASS5_TO_IDX, IDX_TO_CLASS5, NUM_CLASSES, get_class_name, get_class_idx

CLASS5_MAP = CLASS5_TO_IDX


def get_default_transform(img_size: int = 224, is_train: bool = False):
    """
    Standard torchvision pipeline matching OsteoXAI backbone specifications.
    Normalization strictly uses ImageNet mean/std.
    """
    mean = [0.485, 0.456, 0.406]
    std = [0.229, 0.224, 0.225]

    if is_train:
        return T.Compose([
            T.Resize((img_size, img_size)),
            T.RandomRotation(degrees=10),
            T.RandomAffine(degrees=0, translate=(0.05, 0.05), scale=(0.95, 1.05)),
            T.ColorJitter(brightness=0.1, contrast=0.1),
            T.ToTensor(),
            T.Normalize(mean=mean, std=std)
        ])
    else:
        return T.Compose([
            T.Resize((img_size, img_size)),
            T.ToTensor(),
            T.Normalize(mean=mean, std=std)
        ])


class BoneTumor5ClassDataset(Dataset):
    """
    5-Class Bone Tumor Radiograph Dataset.
    Loads plain bone radiographs, converts to RGB, applies transforms,
    and returns (image, class5_label, metadata).
    """
    def __init__(self, manifest_or_df, root_dir: str = ".", transform=None, img_size: int = 224, is_train: bool = False):
        if isinstance(manifest_or_df, str):
            if not os.path.exists(manifest_or_df):
                raise FileNotFoundError(f"Manifest file not found: {manifest_or_df}")
            self.df = pd.read_csv(manifest_or_df)
        elif isinstance(manifest_or_df, pd.DataFrame):
            self.df = manifest_or_df.copy().reset_index(drop=True)
        else:
            raise TypeError("manifest_or_df must be a file path string or pandas DataFrame")

        self.root_dir = root_dir
        self.img_size = img_size
        self.is_train = is_train

        if transform is not None:
            self.transform = transform
        else:
            self.transform = get_default_transform(img_size=img_size, is_train=is_train)

        # Standardize labels
        if 'class_5' in self.df.columns:
            self.labels = self.df['class_5'].astype(int).tolist()
        elif 'class_name' in self.df.columns:
            self.labels = [CLASS5_MAP[str(c).strip()] for c in self.df['class_name']]
        else:
            raise ValueError("DataFrame must contain 'class_5' or 'class_name' column.")

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx: int):
        row = self.df.iloc[idx]
        img_path = row['image_path']
        if not os.path.isabs(img_path) and not os.path.exists(img_path):
            candidate = os.path.join(self.root_dir, img_path)
            if os.path.exists(candidate):
                img_path = candidate

        # Load image safely
        try:
            image = Image.open(img_path).convert('RGB')
        except Exception as e:
            # Fallback zero image if file corrupted (should not happen on Tier A)
            image = Image.new('RGB', (self.img_size, self.img_size), (0, 0, 0))

        if self.transform is not None:
            image = self.transform(image)

        class5_label = int(self.labels[idx])

        metadata = {
            'image_path': str(row.get('image_path', '')),
            'filename': str(row.get('filename', '')),
            'patient_group': str(row.get('patient_group', '')),
            'original_subtype': str(row.get('original_subtype', '')),
            'source_pool': str(row.get('source_pool', '')),
            'tier': str(row.get('tier', 'A')),
            'anatomical_site': str(row.get('anatomical_site', 'Unknown')),
            'sha256': str(row.get('sha256', '')),
            'class_name': CLASS5_LABELS[class5_label]
        }

        return image, class5_label, metadata
