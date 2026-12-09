#!/usr/bin/env python3
"""Assertions against rendered JSON-LD in the Hugo fixture site."""
import json
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
expected_currency = sys.argv[2] if len(sys.argv) > 2 else "USD"

def load(path):
    html = path.read_text(encoding="utf-8")
    matches = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>',
        html,
        flags=re.DOTALL,
    )
    assert len(matches) == 1, f"{path}: expected one JSON-LD script, got {len(matches)}"
    return json.loads(matches[0])

minimal = load(root / "standalone/index.html")
for key in ("numberOfBedrooms", "numberOfFullBathrooms", "numberOfPartialBathrooms",
            "numberOfBathroomsTotal", "occupancy", "petsAllowed", "offers",
            "additionalProperty", "image", "keywords", "description"):
    assert key not in minimal, f"minimal rental unexpectedly contains {key}"

explicit = load(root / "zero-false/index.html")
assert explicit["numberOfBedrooms"] == 0
assert explicit["numberOfFullBathrooms"] == 0
assert explicit["numberOfPartialBathrooms"] == 0
assert explicit["numberOfBathroomsTotal"] == 0
assert explicit["occupancy"]["maxValue"] == 0
assert explicit["petsAllowed"] is False
deposit = next(p for p in explicit["additionalProperty"] if p["name"] == "Security deposit")
assert deposit["value"] == 0
assert deposit["unitText"] == expected_currency

grouped = load(root / "grouped/index.html")
assert len(grouped["offers"]) == 1
assert grouped["offers"][0]["priceSpecification"]["price"] == 450
assert grouped["offers"][0]["priceSpecification"]["priceCurrency"] == expected_currency
assert grouped["offers"][0]["availability"] == "https://schema.org/OutOfStock"
assert grouped["offers"][0]["availabilityStarts"] == "2027-01-01"
assert any(p["name"] == "Physical units represented" for p in grouped["additionalProperty"])
assert any(p["name"] == "Number of physical units represented" and p["value"] == 3
           for p in grouped["additionalProperty"])

building = load(root / "building/index.html")
assert building["@type"] == "ApartmentComplex"
assert "offers" not in building
assert any("building-exterior.svg" in image for image in building["image"])

unit = load(root / "building/unit-a/index.html")
assert any("unit-photo.svg" in image for image in unit["image"] if isinstance(image, str))
assert any("building-exterior.svg" in image for image in unit["image"] if isinstance(image, str))
floorplan = next(image for image in unit["image"] if isinstance(image, dict))
assert floorplan["@type"] == "ImageObject"
assert floorplan["contentUrl"].endswith("/building/unit-a/floorplan.svg")
assert floorplan["caption"] == "Two-bedroom unit floorplan"
assert floorplan["description"] == "Floorplan showing two bedrooms, kitchen, and living room"
assert unit["containedInPlace"]["@id"].endswith("/building/")


details = load(root / "property-details/index.html")
assert details["description"] == "Bright living room with large windows Recently renovated kitchen"
assert details["keywords"] == ["renovated", "near-transit"]
assert details["occupancy"]["maxValue"] == 4
feature_names = {feature["name"] for feature in details["amenityFeature"]}
assert feature_names == {
    "Air conditioning",
    "On-site laundry",
    "Off-street parking",
    "Covered parking",
}
properties = {item["name"]: item["value"] for item in details["additionalProperty"]}
assert properties["Physical floor"] == 0
assert properties["Internal levels"] == 2
assert properties["Layout"] == "Two-level apartment with bedrooms upstairs"

property_data = load(root / "index.html")
assert property_data["telephone"] == "555-0100"
assert property_data["address"]["addressLocality"] == "Example City"

print("JSON-LD assertions passed.")
