"""Input schema for the branding pipeline."""
from pydantic import BaseModel, Field
from typing import List, Optional


class BrandingRequest(BaseModel):
    product_description:    str         = Field(..., min_length=5)
    business_category:      str         = "EdTech / Online Learning"
    target_audience:        str         = "Working professionals"
    industry:               str         = "Technology"
    brand_tone:             List[str]   = ["intelligent", "warm"]
    key_features:           List[str]   = []
    competitor_names:       List[str]   = []
    desired_emotions:       List[str]   = ["confidence", "progress"]
    country_region:         str         = "India"
    preferred_naming_style: Optional[str] = None
    revision_constraint:    Optional[str] = None   # set on revision cycles

    class Config:
        json_schema_extra = {
            "example": {
                "product_description": "AI-powered adaptive learning platform for working professionals",
                "business_category":   "EdTech / Online Learning",
                "target_audience":     "Working professionals aged 25–40",
                "brand_tone":          ["intelligent", "warm"],
                "competitor_names":    ["Coursera", "Udemy", "DataCamp"],
                "desired_emotions":    ["confidence", "progress"],
                "country_region":      "India",
            }
        }
