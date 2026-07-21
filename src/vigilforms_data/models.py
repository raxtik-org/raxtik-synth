from typing import List, Optional
from pydantic import BaseModel, Field


class Patient(BaseModel):
    patient_id: str = Field(..., description="Unique patient identifier")
    age: Optional[int] = Field(None, ge=0, le=125, description="Age of the patient")
    age_unit: Optional[str] = Field("Years", description="Age unit (e.g., Years, Months, Days)")
    gender: Optional[str] = Field(None, description="Gender of the patient (e.g., Male, Female, Other)")
    weight: Optional[float] = Field(None, ge=0.0, description="Patient weight in kg")


class Product(BaseModel):
    product_name: str = Field(..., description="Name of the suspect or concomitant drug")
    dosage: Optional[str] = Field(None, description="Dosage regimen (e.g., 500mg BID)")
    route: Optional[str] = Field(None, description="Route of administration (e.g., Oral, IV)")
    indication: Optional[str] = Field(None, description="Indication for use")
    is_suspect: bool = Field(True, description="True if the drug is suspected to have caused the reaction")


class Reaction(BaseModel):
    reaction_term: str = Field(..., description="Adverse reaction term (e.g., MedDRA Preferred Term)")
    onset_date: Optional[str] = Field(None, description="Onset date of the reaction")
    outcome: Optional[str] = Field(None, description="Outcome of the reaction (e.g., Recovered, Fatal)")


class AdverseEventCase(BaseModel):
    case_id: str = Field(..., description="Unique safety report case identifier")
    patient: Patient
    products: List[Product] = Field(default_factory=list)
    reactions: List[Reaction] = Field(default_factory=list)
    narrative: Optional[str] = Field(None, description="Unstructured clinical case narrative summary")
