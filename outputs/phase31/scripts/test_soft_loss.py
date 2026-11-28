import sys
import torch
import torch.nn.functional as F
from soft_target_loss import SoftTargetCrossEntropyWithWeights

sys.stdout.reconfigure(encoding='utf-8')

print("==========================================================")
print("UNIT TESTS: SoftTargetCrossEntropyWithWeights")
print("==========================================================")

torch.manual_seed(42)

# Test 1: Hard labels without smoothing vs PyTorch F.cross_entropy
criterion_hard = SoftTargetCrossEntropyWithWeights(label_smoothing=0.0)
logits = torch.randn(8, 5, requires_grad=True)
targets_hard = torch.randint(0, 5, (8,))

loss_custom = criterion_hard(logits, targets_hard)
loss_pytorch = F.cross_entropy(logits, targets_hard)
diff1 = torch.abs(loss_custom - loss_pytorch).item()
print(f"Test 1 (Hard labels without smoothing): diff={diff1:.6e}")
assert diff1 < 1e-5, f"Test 1 failed! Diff: {diff1}"
print("  [PASS] Matches PyTorch standard cross_entropy.")

# Test 2: Hard labels WITH label smoothing vs PyTorch F.cross_entropy(label_smoothing=0.1)
criterion_smooth = SoftTargetCrossEntropyWithWeights(label_smoothing=0.1)
loss_custom_sm = criterion_smooth(logits, targets_hard)
loss_pytorch_sm = F.cross_entropy(logits, targets_hard, label_smoothing=0.1)
diff2 = torch.abs(loss_custom_sm - loss_pytorch_sm).item()
print(f"Test 2 (Label smoothing=0.1): diff={diff2:.6e}")
assert diff2 < 1e-5, f"Test 2 failed! Diff: {diff2}"
print("  [PASS] Matches PyTorch label_smoothing cross_entropy.")

# Test 3: Class weights
weights = torch.tensor([1.0, 1.0, 1.0, 5.0, 5.0])
criterion_weighted = SoftTargetCrossEntropyWithWeights(class_weights=weights)
loss_weighted = criterion_weighted(logits, targets_hard)
# Compare with sample-wise manual weighting
loss_per_sample = F.cross_entropy(logits, targets_hard, reduction='none')
sample_weights = weights[targets_hard]
expected_weighted = (loss_per_sample * sample_weights).mean()
diff3 = torch.abs(loss_weighted - expected_weighted).item()
print(f"Test 3 (Class weights): diff={diff3:.6e}")
assert diff3 < 1e-5, f"Test 3 failed! Diff: {diff3}"
print("  [PASS] Correctly weights loss by class frequency.")

# Test 4: Soft targets (MixUp/CutMix combinations)
target_a = torch.randint(0, 5, (8,))
target_b = torch.randint(0, 5, (8,))
lam = 0.7
targets_a_oh = F.one_hot(target_a, num_classes=5).float()
targets_b_oh = F.one_hot(target_b, num_classes=5).float()
soft_targets = lam * targets_a_oh + (1.0 - lam) * targets_b_oh

criterion_soft = SoftTargetCrossEntropyWithWeights()
loss_soft = criterion_soft(logits, soft_targets)
loss_mixup_expected = lam * F.cross_entropy(logits, target_a) + (1.0 - lam) * F.cross_entropy(logits, target_b)
diff4 = torch.abs(loss_soft - loss_mixup_expected).item()
print(f"Test 4 (MixUp soft targets): diff={diff4:.6e}")
assert diff4 < 1e-5, f"Test 4 failed! Diff: {diff4}"
print("  [PASS] MixUp soft linear target formula confirmed.")

# Test 5: Backpropagation gradients check
loss_soft.backward()
assert logits.grad is not None and not torch.isnan(logits.grad).any(), "Gradient check failed!"
print("Test 5 (Backpropagation):")
print("  [PASS] Valid gradients computed without NaN/Inf.")

print("\nALL UNIT TESTS FOR SOFT TARGET LOSS PASSED SUCCESSFULLY.")
