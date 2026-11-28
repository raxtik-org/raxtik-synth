from pydantic import BaseModel, Field


class LabTest(BaseModel):
    """Results of tests and procedures relevant to the investigation (E2B Section F.r / CIOMS Box 12)."""

    test_name: str = Field(
        ..., description="F.r.2.1: Test name as reported or standard laboratory test"
    )
    test_date: str | None = Field(
        None, description="F.r.1: Date of test/procedure (YYYY-MM-DD)"
    )
    test_meddra_code: str | None = Field(
        None, description="F.r.2.2b: MedDRA code for test name"
    )
    meddra_version: str | None = Field(
        None, description="F.r.2.2a: MedDRA dictionary version"
    )
    test_result_code: str | None = Field(
        None,
        description="F.r.3.1: Test result qualifier or status code (e.g. ABNORMAL, POSITIVE)",
    )
    result_value: str | float | None = Field(
        None, description="F.r.3.2: Quantitative or qualitative test result"
    )
    result_unit: str | None = Field(
        None,
        description="F.r.3.3: Unit of measurement (UCUM or standard clinical unit)",
    )
    result_unstructured: str | None = Field(
        None, description="F.r.3.4: Unstructured result data or narrative description"
    )
    normal_low: str | float | None = Field(
        None, description="F.r.4: Reference range lower limit"
    )
    normal_high: str | float | None = Field(
        None, description="F.r.5: Reference range upper limit"
    )
    more_info_available: bool | str | None = Field(
        None,
        description="F.r.7: More information available flag (True/False or Yes/No)",
    )
    comments: str | None = Field(
        None, description="F.r.6: Comments or clinical notes regarding the test"
    )
