# Paper Review: Double-Gate FeFET for Astrocyte and Dendrite Dynamics

**Citation**
Z. Jiang, A. N. M. N. Islam, Z. Han, Z. Zhao, F. Müller, J. Duan, H. Mulaosmanovic, S. Dünkel, S. Beyer, S. Dutta, V. Narayanan, T. Kämpfe, S. G. Cardwell, F. Chance, A. Sengupta, and K. Ni, "A Bio-inspired Asymmetric Double-Gate Ferroelectric FET for Emulating Astrocyte and Dendrite Dynamics in Neuromorphic Systems," arXiv:2504.14466 [cs.ET], April 2025 (preprint, not yet peer-reviewed).
[arXiv](https://arxiv.org/abs/2504.14466)

Institutions: University of Notre Dame, Penn State, UT Dallas, Fraunhofer IPMS, GlobalFoundries, TU Braunschweig and Sandia National Laboratories.

**Contents:** [Summary](#1-summary) · [Device](#2-the-device) · [Measurements](#3-key-measurements) · [Applications](#4-applications) · [My views](#5-my-views) · [Improvements](#6-suggested-improvements-and-extensions) · [My experiment](#7-my-follow-up-experiment) · [Glossary](#8-glossary)

---

## 1. Summary

Today's neuromorphic hardware models only **neurons and synapses**. In the brain, **astrocytes** (glial cells, about half of all brain cells) and **dendrites** also shape computation: astrocytes regulate synapses and support self-repair, and dendrites adjust the gain of incoming signals.

The paper shows that **one transistor**, a double-gate ferroelectric FET (DG-FeFET), can provide both:
- a **stored synaptic weight** (non-volatile, set through the ferroelectric top gate), and
- a **live gain control** (through the non-ferroelectric back gate),

so that the effective weight is roughly **weight × gain**. The authors confirm this on industrial devices and use it in three simulated applications: **self-repair**, **homeostasis** and a **dragonfly prey-interception** model.

## 2. The device

| Part | Role |
|---|---|
| **Top gate (TG)** with 10 nm doped HfO₂ ferroelectric | Stores the synaptic weight through partial polarization switching (analog states) |
| **Back gate (BG)** under the buried oxide (BOX) | Shifts the threshold voltage linearly, so it scales the conductance: the astrocyte or dendrite "knob" |
| **Thin silicon channel** between the gates | Couples the two gates electrically |

- Platform: GlobalFoundries **22 nm FDSOI** (fully-depleted silicon-on-insulator).
- Key relation (paper's Eq. 2): conductance at a back-gate voltage is a **linear function of the conductance at 0 V**, with a slope that grows linearly with V_BG. In simple terms, **G_eff ≈ k(V_BG) × G_stored**.
- Back-gate coupling coefficient measured: **γ_TG = 0.11** (the top-gate threshold moves 0.11 V per 1 V on the back gate).
- In an array, all back gates in a **column** are tied together, so there is **one gain per output neuron**. This keeps wiring simple.

## 3. Key measurements

- **Linear back-gate control:** threshold voltage shifts linearly with V_BG for both low- and high-threshold states; the memory window stays constant.
- **Three programming schemes** were compared: identical pulses (fewest states), pulse-width modulation (more states, but asymmetric and nonlinear), and **pulse-amplitude modulation (best: nearly linear and symmetric)**.
- **Repeatability:** weight programming plus back-gate modulation was reproducible over **10 repeated cycles**.
- **Retention:** negligible degradation for all intermediate states up to **10³ s** at room temperature.
- **Array test:** a **7×8 array** (500×500 nm² devices) performed multiply-accumulate; column current grew **linearly with 1 to 7 activated cells**.

## 4. Applications

All three applications are **simulations** that use the measured device behaviour.

**a) Self-repair (astrocyte function).** A 784-input, 400-output spiking network was trained on MNIST with unsupervised, device-calibrated STDP (BindsNET), reaching **88.18%** baseline accuracy. Stuck-at-zero faults were injected, then each column was boosted by a back-gate gain k, set from the ratio of weight sums before and after the fault, during one retraining epoch.

| Faults | After faults | Retrain **with** back-gate repair | Retrain **without** back gate |
|---|---|---|---|
| 60% | 77.63% | **82.12%** | 31.56% |
| 70% | 67.12% | **78.42%** | 33.03% |
| 80% | 34.03% | **76.39%** | 45.92% |
| 90% | 9.84% | **70.39%** | 9.80% |

**b) Homeostasis.** Instead of raising a neuron's firing threshold after it fires, the back-gate voltage of its column is lowered. This reached **80.63%** (100 output neurons) and **85.74%** (225 output neurons) on MNIST.

**c) Dragonfly prey interception (dendrite function).** Visual input is applied to the drain, tuning weights are stored with the top gate, and proprioceptive input is applied to the back gate. The array multiplies them, f(x)·g(y), to perform a coordinate transformation that steers the simulated dragonfly toward its prey (in a 2-D plane).

## 5. My views

**Strengths**
1. **Elegant use of an existing device.** The back gate already exists in FDSOI technology; the paper turns a known effect into a new neuromorphic function without extra circuits.
2. **Measured on an industrial 22 nm platform**, not only simulated, which makes the device claims credible.
3. **One mechanism, three functions:** self-repair, homeostasis and dendritic multiplication all reuse the same column-wise gain.
4. **Hardware-friendly design choice:** one back-gate line per column keeps routing simple.

**Limitations and open questions**
1. **The system-level results are simulated.** The hardware demonstration is a 7×8 multiply-accumulate test; self-repair, homeostasis and the dragonfly model are not run end to end on the array.
2. **Repair is per column, not per synapse.** A column gain can make up for lost total strength, but it cannot restore the *pattern* of a damaged weight map. Retraining is still needed, and retraining requires on-chip learning circuits.
3. **The repair gain depends on knowing the weights before the fault** (w_prior), which must be stored somewhere, for example in software.
4. **No energy or area cost is reported** for generating many per-column back-gate voltages (the experiments used about −5 V to +5 V). For edge hardware, these driver and DAC costs could dominate.
5. **Precision of the back-gate voltage is not analysed.** Real hardware generates V_BG with a DAC of limited resolution, and the paper does not say how many levels are needed. (I study this in Section 7.)
6. **Retention was shown for 10³ s at room temperature** only; longer times and higher temperatures matter for deployment.
7. **A result I want to understand better:** at 60% faults, retraining *without* the back gate drops accuracy from 77.63% to 31.56%, below the faulty network itself. This may come from the unsupervised STDP learning rule, but the paper does not explain it.
8. **Code is available only on request**, which makes independent reproduction harder.

## 6. Suggested improvements and extensions

1. **Quantify the precision the gain needs.** Find the minimum DAC resolution for V_BG and test non-uniform (e.g. logarithmic) voltage levels. *My toy experiment below suggests the spacing of levels matters as much as the number of bits.*
2. **Build a digital twin on an FPGA.** Emulate the DG-FeFET synapse (quantized stored weight × quantized column gain, with device noise) in a bit-accurate FPGA model connected to LIF neurons. This would allow fast, large-scale testing of self-repair and homeostasis before chips are built, and fits my FPGA SNN work.
3. **Add device variation.** Model device-to-device spread in γ_TG and mobility, since the back gate also amplifies variation, and measure how repair accuracy degrades.
4. **Explore gain granularity.** Compare one gain per column with one gain per group of rows, trading wiring cost against repair quality.
5. **Report energy.** Include back-gate driver and DAC energy so the approach can be compared with CMOS homeostasis or repair circuits.
6. **Repair without retraining.** Investigate how far the gain alone can recover accuracy, which would avoid on-chip learning circuits.

## 7. My follow-up experiment

I wrote a small, transparent experiment to test improvement 1: **[experiments/self-repair-precision](../experiments/self-repair-precision/)**.

> This is a simplified software study inspired by the paper, **not a reproduction**: a single-layer non-negative classifier on the 8×8 scikit-learn digits dataset, not a spiking network on MNIST.

![Self-repair precision results](../experiments/self-repair-precision/self_repair_precision.png)

**What I found (mean of 10 random fault patterns; baseline 92.4%):**
- **The gain alone helps a lot at moderate fault rates:** at 20% faults, accuracy goes from 70.5% to 85.4% *without any retraining*.
- **In my simple model, retraining did most of the work.** Retraining plus the gain was slightly better than retraining alone up to 70% faults (for example 84.2% vs 82.2% at 40%), but worse at 80–90% faults, where the gain becomes very large. This differs from the paper, possibly because I use supervised training instead of unsupervised STDP.
- **How the gain levels are spaced matters as much as the bit count.** With a gain range of 1 to 12:
  - 4-bit, **evenly spaced** levels: 57.2% at 20% faults (worse than no repair), because the needed gains (about 1.2 to 2) fall between the coarse steps.
  - 4-bit, **logarithmically spaced** levels: 82.9%, close to full precision (85.4%).
  - With retraining, even 3-bit log-spaced levels matched full precision, because retraining absorbs the rounding error.

**Takeaway:** a back-gate driver with about **4 bits and non-uniform (logarithmic) voltage levels** may be enough for gain-based repair. Testing this in the paper's spiking network and on FPGA hardware is my next step.

## 8. Glossary

- **FeFET:** a transistor with a ferroelectric layer in the gate that keeps its polarization without power, so it can store a weight.
- **FDSOI:** fully-depleted silicon-on-insulator, a transistor technology with a thin silicon layer on an insulating oxide, which allows a second (back) gate.
- **Astrocyte:** a glial brain cell that regulates synapses and supports repair.
- **Dendrite:** the branched input part of a neuron that can scale incoming signals.
- **STDP:** spike-timing-dependent plasticity, a learning rule based on the timing of input and output spikes.
- **Homeostasis:** keeping neuron activity balanced so that no single neuron dominates learning.
- **Stuck-at-zero fault:** a synapse that no longer passes any signal.

---
*Review by Wajeeha Umar. Figures and numbers in Sections 2–4 are from the paper; Sections 5–7 are my own analysis.*
