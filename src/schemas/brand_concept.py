"""Output schemas for brand concepts and the final brand package."""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


class DomainResult(BaseModel):
    domain:    str
    available: bool


class ColorSwatch(BaseModel):
    hex:  str
    name: str


class ScoreDimensions(BaseModel):
    memorability:    int = Field(..., ge=0, le=100)
    domain_avail:    int = Field(..., ge=0, le=100)
    differentiation: int = Field(..., ge=0, le=100)
    tone_alignment:  int = Field(..., ge=0, le=100)
    trend_relevance: int = Field(..., ge=0, le=100)
    cultural_fit:    int = Field(..., ge=0, le=100)

    @property
    def composite(self) -> float:
        return (
            self.memorability    * 0.25
            + self.domain_avail  * 0.20
            + self.differentiation * 0.20
            + self.tone_alignment  * 0.15
            + self.trend_relevance * 0.10
            + self.cultural_fit    * 0.10
        )


class BrandConcept(BaseModel):
    id:               str
    name:             str
    overall_score:    int               = Field(..., ge=0, le=100)
    archetype:        str
    brand_story:      str
    taglines:         List[str]         = []
    domains:          List[DomainResult] = []
    colors:           List[ColorSwatch]  = []
    score_dimensions: Dict[str, int]     = {}
    logo_style_prompt: str              = ""
    campaign_concept:  str              = ""
    hashtag:           str              = ""


class BrandPackage(BaseModel):
    session_id:       str
    brand_name:       str
    tagline:          str
    all_taglines:     List[str]          = []
    archetype:        str                = ""
    brand_story:      str                = ""
    colors:           List[Dict]         = []
    domains:          List[Dict]         = []
    overall_score:    int                = 0
    score_dimensions: Dict[str, int]     = {}
    logo_style_prompt: str              = ""
    campaign_concept:  str              = ""
    hashtag:           str              = ""
    social_handles:    Dict[str, str]    = {}
    generated_at:      str              = ""
    product_brief:     str              = ""
    pdf_path:          Optional[str]    = None
