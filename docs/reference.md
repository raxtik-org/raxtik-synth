# API Reference

This page provides the API reference for `vigilforms-data` generators and data models.

---

## 🏗️ Generators & Orchestration

### Base Generator Architecture

```{eval-rst}
.. autoclass:: vigilforms_data.generators.base.BaseGenerator
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.base.BaseLookupSource
   :members:
   :undoc-members:
   :show-inheritance:
```

### Case Generator & Orchestrator

```{eval-rst}
.. autoclass:: vigilforms_data.generators.case.CaseGenerator
   :members:
   :undoc-members:
   :show-inheritance:
```

### Case Data Sources (Real-World ETL & Synthetic)

```{eval-rst}
.. autoclass:: vigilforms_data.sources.base.CaseSourceType
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.sources.base.BaseCaseSource
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.sources.faers.FAERSSource
   :members:
   :undoc-members:
   :show-inheritance:
```

### Patient Generator & Configuration

```{eval-rst}
.. autoclass:: vigilforms_data.generators.patient.PatientGenerator
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.patient.PatientGenConfig
   :members:
   :undoc-members:
   :show-inheritance:
```

### Event Generator & Configuration

```{eval-rst}
.. autoclass:: vigilforms_data.generators.event.ReactionGenerator
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.event.EventGenConfig
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.event.SeriousnessGenerator
   :members:
   :undoc-members:
   :show-inheritance:
```

### Drug & Product Generator

```{eval-rst}
.. autoclass:: vigilforms_data.generators.drug.ProductGenerator
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.drug.DrugGenConfig
   :members:
   :undoc-members:
   :show-inheritance:
```

### Reporter & Manufacturer Generator

```{eval-rst}
.. autoclass:: vigilforms_data.generators.reporter.generator.ReporterGenerator
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.reporter.ReporterGenConfig
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.reporter.ManufacturerGenerator
   :members:
   :undoc-members:
   :show-inheritance:
```

### Narrative Generator

```{eval-rst}
.. autoclass:: vigilforms_data.generators.narrative.generator.NarrativeGenerator
   :members:
   :undoc-members:
   :show-inheritance:

.. autoclass:: vigilforms_data.generators.narrative.NarrativeGenConfig
   :members:
   :undoc-members:
   :show-inheritance:
```

---

## 📋 Clinical Models (ICH E2B R3 / FDA BFC)

### Section C: Case Safety Report Identification & Sources

#### C.1: Case Safety Report (Root)

```{eval-rst}
.. autoclass:: vigilforms_data.models.case.AdverseEventCase
   :members:
   :undoc-members:
   :show-inheritance:
```

#### C.2: Primary Source(s) of Information

```{eval-rst}
.. autoclass:: vigilforms_data.models.reporter.Reporter
   :members:
   :undoc-members:
   :show-inheritance:
```

#### C.3: Information on Sender and Receiver

```{eval-rst}
.. autoclass:: vigilforms_data.models.reporter.Manufacturer
   :members:
   :undoc-members:
   :show-inheritance:
```

#### C.5: Study Identification

```{eval-rst}
.. autoclass:: vigilforms_data.models.clinical.StudyInfo
   :members:
   :undoc-members:
   :show-inheritance:
```

---

### Section D: Patient Characteristics & Medical History

#### D.1: Patient Demographics & Characteristics

```{eval-rst}
.. autoclass:: vigilforms_data.models.patient.Patient
   :members:
   :undoc-members:
   :show-inheritance:
```

#### D.2: Medical History and Pre-Existing Conditions

```{eval-rst}
.. autoclass:: vigilforms_data.models.narrative.MedicalHistoryItem
   :members:
   :undoc-members:
   :show-inheritance:
```

#### D.7: Details of Death

```{eval-rst}
.. autoclass:: vigilforms_data.models.patient.DeathDetails
   :members:
   :undoc-members:
   :show-inheritance:
```

#### D.10: Information on Parent (Pediatric / Lactation Cases)

```{eval-rst}
.. autoclass:: vigilforms_data.models.clinical.ParentInfo
   :members:
   :undoc-members:
   :show-inheritance:
```

---

### Section E: Reaction(s) / Event(s)

#### E.i: Adverse Reaction Details

```{eval-rst}
.. autoclass:: vigilforms_data.models.event.Reaction
   :members:
   :undoc-members:
   :show-inheritance:
```

#### E.i.3: Seriousness Criteria

```{eval-rst}
.. autoclass:: vigilforms_data.models.event.SeriousnessCriteria
   :members:
   :undoc-members:
   :show-inheritance:
```

---

### Section F: Results of Tests and Procedures

#### F.r: Laboratory Tests & Diagnostic Procedures

```{eval-rst}
.. autoclass:: vigilforms_data.models.tests.LabTest
   :members:
   :undoc-members:
   :show-inheritance:
```

---

### Section G: Drug(s) & Medical Device(s) Information

#### G.k: Medicinal Product Information

```{eval-rst}
.. autoclass:: vigilforms_data.models.drug.Product
   :members:
   :undoc-members:
   :show-inheritance:
```

#### Medical Device Details (Combination Products / BFC)

```{eval-rst}
.. autoclass:: vigilforms_data.models.clinical.DeviceDetails
   :members:
   :undoc-members:
   :show-inheritance:
```

#### G.k.9.i: Drug-Reaction Causality Assessment

```{eval-rst}
.. autoclass:: vigilforms_data.models.clinical.CausalityAssessment
   :members:
   :undoc-members:
   :show-inheritance:
```

---

### Section H: Narrative Case Summary

#### H.1: Case Narrative Summary Text

```{eval-rst}
.. autoclass:: vigilforms_data.models.narrative.CaseNarrative
   :members:
   :undoc-members:
   :show-inheritance:
```
