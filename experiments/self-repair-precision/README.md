# Self-Repair Gain Precision: How Many Bits Does an Astrocyte Need?

A small software experiment inspired by the double-gate FeFET self-repair idea in Jiang et al., arXiv:2504.14466 (2025). [My paper review](../../papers/Jiang2025_DG-FeFET_astrocyte-dendrite.md)

## Question

In the paper, a back-gate voltage multiplies every synapse in a column by a gain **k**, so healthy synapses compensate for faulty ones. Real hardware creates that voltage with a digital-to-analog converter of limited resolution. **How many bits does k need, and does the spacing of its levels matter?**

## Method

- **Data:** scikit-learn 8×8 handwritten digits (1,797 images, 10 classes), 70/30 train/test split.
- **Model:** single-layer classifier with **non-negative weights** (like device conductances).
- **Faults:** random stuck-at-zero faults at 0–90%, averaged over 10 random patterns.
- **Repair gain:** k = sum(weights before fault) / sum(weights after fault), per column, the same rule as the paper.
- **Precision:** k quantized to 2, 3 or 4 bits over [1, 12], with linear or logarithmic level spacing, with and without a short retraining.

## Results

![Results](self_repair_precision.png)

| Faults | No repair | Gain k (full) | k 4-bit linear | k 4-bit log | Retrain only | Retrain + k |
|---|---|---|---|---|---|---|
| 20% | 70.5% | 85.4% | 57.2% | 82.9% | 88.9% | 89.5% |
| 40% | 51.0% | 75.5% | 56.7% | 72.8% | 82.2% | 84.2% |
| 60% | 41.7% | 58.7% | 52.6% | 57.4% | 70.2% | 71.8% |
| 80% | 26.7% | 37.4% | 40.3% | 39.7% | 50.6% | 41.9% |

Full numbers: [results.csv](results.csv)

## Findings

1. The gain alone recovers much of the lost accuracy at moderate fault rates, with no retraining.
2. **Level spacing matters:** 4-bit log-spaced levels nearly match full precision, while 4-bit linear levels perform poorly, because most needed gains are small (1.2–2).
3. With retraining, 3 bits (log-spaced) are enough.
4. At very high fault rates (80–90%) a large gain makes retraining unstable in this model.

## Limitations

This is a toy study: a single-layer supervised classifier, not the paper's 784×400 spiking network with unsupervised STDP, and no device noise or variation. Results show trends, not hardware numbers.

## Run it

```bash
pip install -r requirements.txt
python self_repair_precision.py
```
Runs in under 10 seconds on a laptop and recreates `results.csv` and `self_repair_precision.png`.

## Next steps

- Repeat in a spiking network with STDP (BindsNET or snnTorch).
- Add device variation to the stored weights and to the gain.
- Implement the quantized column gain in my FPGA LIF neuron hardware.



*Initial script developed with AI assistance; extensions, analysis and conclusions are my own.*
