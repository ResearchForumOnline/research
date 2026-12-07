---
title: "LED Light and Wi-Fi Signals: A Quantitative Comparison of Frequency, Photon Energy and Measurement"
author: "Shafaet Brady Hussain"
date: 2026-12-07
status: "independent working paper; calculated examples and proposed measurement protocol"
license: "CC BY 4.0 for the author's original manuscript"
---

# LED Light and Wi-Fi Signals: A Quantitative Comparison of Frequency, Photon Energy and Measurement

Shafaet Brady Hussain | Independent researcher, ResearchForumOnline | 7 December 2026

## Abstract

A historical forum post discussed electromagnetic radiation from LED lamps and Wi-Fi devices, but its reported measurements and statistical claims cannot be independently verified from the recovered text. This paper replaces those claims with a transparent comparison of the physical quantities involved and a proposed measurement plan. Using exact SI constants, we calculate photon energy and vacuum wavelength for 2.4 GHz and 5 GHz examples and frequency and photon energy for a 550 nm visible-light example. A 550 nm photon has approximately 109,000 times the energy of a 5 GHz photon; that ratio does not compare emitted power, received exposure or biological risk. No device was measured, no health or safety conclusion is drawn, and the worked example does not describe the complete emission spectrum of any particular lamp or router.

## 1. Context and correction of the historical record

A ResearchForumOnline forum entry recorded under the account `support` compared LED bulbs with wireless devices and described an experiment, a statistical difference and observations involving insects. The recovered text does not provide the underlying observations, individual device measurements, calibration records, statistical analysis or sufficient reproducibility details to independently verify those claims. Their status is unverified; this does not establish whether an experiment was or was not performed. Account names in a backup do not independently prove authorship or original public visibility. This new paper does not reproduce the forum text and does not report those prior claims as findings.

The original question is useful once divided into distinct, measurable questions: What frequencies are involved? What is the energy associated with one photon at each frequency? How much radiation from a particular device reaches a particular location? What is the measurement uncertainty? The answers to the first two do not determine the last two. A device can emit across several bands, with differing time variation, direction and source strengths.

## 2. Frequency, wavelength and individual photon energy

Electromagnetic radiation includes both radio waves and visible light [1]. In vacuum, frequency `f`, wavelength `lambda` and speed of light `c` satisfy `f = c / lambda`. The energy of a single photon at frequency `f` is `E = h * f`. SI fixes `h = 6.62607015e-34 J s`, `c = 299792458 m/s` and one electronvolt `= 1.602176634e-19 J` exactly [2, 3]. These relationships and constants describe the calculation; they do not measure an appliance.

| Illustrative component | Frequency | Vacuum wavelength | Energy per photon |
| --- | ---: | ---: | ---: |
| 2.4 GHz | 2.4e9 Hz | 0.124914 m | 9.92560e-6 eV |
| 5 GHz | 5.0e9 Hz | 0.0599585 m | 2.06783e-5 eV |
| Light at 550 nm | 5.45077e14 Hz | 550 nm | 2.25426 eV |

The 550 nm value is a selected visible-light wavelength within the region described by NASA [1], not a claim that a white LED emits a single wavelength. Real sources have a spectral distribution; the selected wireless frequencies are examples rather than a full channel map. Values in the table are calculated from the constants above and rounded. The 550 nm example has about 109,015 times the photon energy of the 5 GHz example because the frequency ratio is the same. The 5 GHz photon energy is about 2.083 times the 2.4 GHz photon energy. Neither statement implies the same ratio for power, dose, injury or safety.

## 3. Why the original comparison requires more information

**Photon energy is not total radiant power.** A source's power depends on the energy carried per unit time, not on the frequency of one photon alone. Exposure at a location also depends on emitted power, distance, geometry, reflections, direction, duration, duty cycle and the spectral distribution. Electrical power consumed by an appliance is not, by itself, a measurement of power emitted at a given frequency. Frequency alone cannot tell us whether one measured router produces a higher radio-frequency field or time-averaged power density than another.

**Different instruments answer different questions.** A lux meter weights optical light by a human-vision response; its reading cannot be equated numerically to RF field strength, power density, or total radiant power. An optical spectroradiometer measures selected optical spectral quantities under its specified calibration and geometry; NIST notes that spectral measurement depends on calibration and can be affected by stray light [4]. A frequency-selective RF instrument measures within its stated frequency range and bandwidth. Near an antenna, electric and magnetic fields and the device's measurement assumptions require attention; a simple far-field conversion is not automatically valid there.

**Physical comparison is not a health assessment.** Photon energy, exposure and interactions differ by wavelength and circumstances. This document does not estimate health risks, determine compliance with any exposure standard or establish that particular products are safe or unsafe. A formal assessment would require an appropriately qualified measurement protocol, actual exposure information and applicable current standards.

## 4. Proposed device-measurement protocol — not performed

1. Define the decision and measurand separately for each band: for example, optical spectral irradiance at a specified observation plane, and time-averaged RF field or power density in a defined band and measurement region. Define units, bandwidth, duration and uncertainty before collecting data.
2. Identify lamp and router models, firmware, tested channels and operating states. Record distance, orientation, room geometry, obstructions and instrument placement. Use no unapproved modifications to the devices.
3. Select independently calibrated equipment appropriate to each band and measurand. Record calibration traceability, instrument bandwidth and detection limits. For RF measurements assess whether the location is in the relevant instrument/antenna near field and select a suitable method; do not infer the required quantity from a device outside its specified operating conditions.
4. Record room background and control operating conditions, including router traffic and duty cycle. Take repeated readings over a prespecified period and multiple orientations or device positions; record raw readings and instrument settings. Avoid claiming that simple background subtraction always removes reflections or coherent interference.
5. Report results by device and band with uncertainty and limitations, including variation between samples and the measurement setup. A cross-device comparison needs an explicitly defined common quantity and matched conditions. Do not compare lux to RF readings as if they were equivalent, or infer biological effects from these calculations.

No calibration, field reading, insect study, health study or device test has been performed for this paper. The protocol is a proposed design; it is not a validated or complete compliance procedure.

## 5. Reproducibility

The numerical examples can be checked with a calculator using `f = c / lambda` and `E_eV = h*f / 1.602176634e-19`. Enter wavelengths in metres, frequencies in hertz and `h` in joule seconds. For example, with `lambda = 550e-9 m`, the result is approximately `2.25426 eV`. Rounding is separate from the exact SI definitions. The calculations support only the quantities tabulated here.

## References

1. NASA Science, “Visible Light.” https://science.nasa.gov/ems/09_visiblelight/
2. NIST, “Meet the Constants.” https://www.nist.gov/si-redefinition/meet-constants
3. NIST, “CODATA Recommended Values of the Fundamental Physical Constants: 2018.” https://pml.nist.gov/cuu/pdf/wall_2018.pdf
4. NIST, “Spectral Measurement.” https://www.nist.gov/pml/sensor-science/optical-radiation/spectral-measurement

## Disclosures

The author is associated with ResearchForumOnline. AI assistance was used to research, calculate and draft this paper. Source-account attribution, the forum entry's original visibility and reuse rights are not independently verified. This working paper has not been peer reviewed. The old forum backup, other people's text and private messages are not included.
