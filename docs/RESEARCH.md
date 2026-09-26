# HEY ISRO — Research Foundations & References

The architecture and design choices of the **HEY ISRO** wake-word activation system are grounded in established TinyML and embedded keyword spotting (KWS) research.

> [!NOTE]
> **Disclaimer**: The cited academic publications represent foundational literature and design references for embedded keyword spotting. They do not claim or prove performance metrics for our specific prototype implementation.

---

## Key Academic Literature

1. **Hello Edge: Keyword Spotting on Microcontrollers**  
   *Zhang et al., 2017*  
   Establishes the Depthwise Separable Convolutional Neural Network (DS-CNN) architecture as an optimal trade-off between parameter size, memory footprint, and detection accuracy for microcontrollers.  
   🔗 [https://arxiv.org/abs/1711.07128](https://arxiv.org/abs/1711.07128)

2. **End-to-End Efficiency in Keyword Spotting: A System-Level Approach for Embedded Microcontrollers**  
   *2025*  
   Investigates system-level power and latency optimization strategies for microcontrollers performing continuous audio monitoring.  
   🔗 [https://arxiv.org/abs/2509.07051](https://arxiv.org/abs/2509.07051)

3. **Sub-mW Keyword Spotting on an MCU**  
   *IEEE, 2022*  
   Demonstrates sub-milliwatt power budgets achievable through hardware duty-cycling and low-power audio feature extraction.  
   🔗 [https://ieeexplore.ieee.org/document/9707596/](https://ieeexplore.ieee.org/document/9707596/)

4. **Low-Resource Low-Footprint Wake-Word Detection using Knowledge Distillation**  
   *Interspeech, 2022*  
   Explores model compression techniques for deploying custom wake-word detectors on edge hardware with limited RAM.  
   🔗 [https://www.isca-archive.org/interspeech_2022/ghosh22_interspeech.html](https://www.isca-archive.org/interspeech_2022/ghosh22_interspeech.html)

5. **Howl: A Deployed, Open-Source Wake Word Detection System**  
   *ACL / NLPOSS, 2020*  
   Provides system design insights for open-source wake-word detection pipelines, dataset curation, and evaluation methodologies.  
   🔗 [https://aclanthology.org/2020.nlposs-1.9/](https://aclanthology.org/2020.nlposs-1.9/)
