# Neuromorphic Notes

My research notes, paper reviews and small experiments on **neuromorphic computing and spiking neural network (SNN) hardware**, with a focus on FPGA and device-level implementations.

**Author:** Wajeeha Umar · [GitHub profile](https://github.com/UMARWAJEEHA)

---

## Research work

| Type | Title | Summary |
|---|---|---|
| Experiment | [Self-repair gain precision](experiments/self-repair-precision/) | How many bits does a hardware self-repair gain need? **4-bit log-spaced levels nearly match full precision; 4-bit linear levels do not.** |
| Paper review | [Double-gate FeFET for astrocyte and dendrite dynamics (Jiang et al., 2025)](papers/Jiang2025_DG-FeFET_astrocyte-dendrite.md) | Summary, critical view and suggested improvements |
| Paper note | [AIDEAL analog-to-feature extraction (Lee et al., 2025)](papers/Lee2025_AIDEAL_analog-to-feature.md) | Energy-efficient sensing and its link to precision in edge AI hardware |
| Hardware project | [Energy-efficient-fpga-snn](https://github.com/UMARWAJEEHA/Energy-efficient-fpga-snn) | SystemVerilog LIF neuron and layer, verified bit-for-bit against a fixed-point Python model with cocotb |

## Paper summaries

**SNNs on FPGA**
- [Spiking Neural Networks on FPGA: A Survey of Methodologies and Recent Advancements (2025)](papers/2025/event-driven-snn-fpga.md)
- [A Robust, Open-Source Framework for Spiking Neural Networks on Low-End FPGAs (2025)](papers/2025/snn-framework-low-end-fpga.md)
- [SpikeExplorer: Hardware-Oriented Design Space Exploration for SNNs on FPGA (2024)](papers/2024/spikexplorer-design-space-snn-fpga.md)
- [Hardware implementation of spiking neural networks](papers/spiking_nn_hardware.md)

**Neuromorphic processors**
- [Intel Loihi overview](papers/loihi_overview.md)

## Hardware notes

- [Analog neuron circuits](hardware/analog_neuron_circuits.md)
- [Loihi vs. TrueNorth architecture](hardware/loihi_vs_truenorth_architecture.md)
- [Mapping neuromorphic concepts to Loihi and TrueNorth](hardware/loihi_truenorth_hardware_mapping.md)

## Concept notes

- [Why FPGAs suit spiking neural networks](notes/why_fpga_for_snn.md)
- [Event-driven processing](notes/event_driven_processing.md)
- [Leaky integrate-and-fire (LIF) neuron](notes/lif_neuron.md)

## Repository structure

```
experiments/   small reproducible experiments (code + results)
papers/        paper summaries and reviews, by year
hardware/      notes on neuron/synapse circuits and neuromorphic chips
notes/         concept notes
references/    reading sources
ROADMAP.md     what I am reading and planning next
```

## What's next

See the [research roadmap](ROADMAP.md).
