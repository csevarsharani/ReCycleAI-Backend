GUIDANCE = {
    "plastic": {
        "description": "Plastic packaging or containers made from polymer resins.",
        "instructions": [
            "Check the item for a resin identification code and local acceptance.",
            "Empty and rinse food residue from containers.",
            "Keep lids attached only when your local recycler requests it.",
        ],
        "disposal": "Place accepted plastic items in the designated recycling stream. Nonaccepted plastic should follow local waste guidance.",
        "environmental_impact": "Recycling suitable plastics can conserve fossil resources and reduce litter and landfill volume.",
        "common_mistakes": ["Putting film or flexible plastic in rigid-container recycling", "Leaving food residue", "Assuming every plastic number is accepted locally"],
    },
    "paper": {
        "description": "Paper products such as office paper, newspapers, and envelopes.",
        "instructions": ["Remove food residue and non-paper attachments", "Keep dry and flatten where requested", "Separate paper with coatings if local rules require it"],
        "disposal": "Use the local paper recycling stream for clean, dry paper.",
        "environmental_impact": "Recycling paper can reduce demand for virgin fiber and lower landfill waste.",
        "common_mistakes": ["Recycling greasy pizza boxes", "Including wet or contaminated paper", "Assuming glossy and coated papers are accepted everywhere"],
    },
    "cardboard": {
        "description": "Corrugated or paperboard packaging.",
        "instructions": ["Remove loose tape and packing materials", "Flatten boxes", "Keep cardboard dry and free from food residue"],
        "disposal": "Place accepted cardboard in the local paper or cardboard recycling stream.",
        "environmental_impact": "Cardboard recycling conserves fiber and reduces the energy and resources needed for new packaging.",
        "common_mistakes": ["Leaving large boxes unflattened", "Recycling wet or grease-soaked cardboard", "Including foam or plastic liners"],
    },
    "glass": {
        "description": "Glass bottles, jars, or other glass containers.",
        "instructions": ["Empty and rinse the container", "Remove lids or caps if local rules require it", "Keep glass unbroken where collection rules require intact containers"],
        "disposal": "Use the designated glass recycling stream when accepted locally.",
        "environmental_impact": "Recycled glass can reduce raw material extraction and save energy in new glass production.",
        "common_mistakes": ["Putting ceramics or mirrors in bottle recycling", "Including broken glass where it is prohibited", "Assuming every glass color is accepted in one stream"],
    },
    "metal": {
        "description": "Metal cans or other recyclable metal containers.",
        "instructions": ["Empty and rinse the item", "Remove non-metal parts if practical", "Check whether local rules require cans to be flattened"],
        "disposal": "Place accepted metal containers in the local metal or mixed recycling stream.",
        "environmental_impact": "Metal recycling can save substantial energy and conserve ores.",
        "common_mistakes": ["Including aerosol cans with contents", "Putting batteries or electronic metal in container recycling", "Assuming sharp scrap is accepted in curbside collection"],
    },
    "organic": {
        "description": "Food scraps or other compostable organic material.",
        "instructions": ["Separate food scraps from packaging", "Use a local compost or food-waste collection program", "Keep plastic bags out unless explicitly accepted"],
        "disposal": "Compost where accepted, or follow local food-waste guidance.",
        "environmental_impact": "Composting can divert organic waste from landfill and create useful soil amendments.",
        "common_mistakes": ["Putting compostables in plastic trash bags", "Including meat or dairy where a local program excludes them", "Assuming every 'compostable' item is accepted by home composting"],
    },
    "trash": {
        "description": "Waste that does not fit a standard recyclable or compostable stream.",
        "instructions": ["Check local guidance for special disposal", "Keep hazardous or electronic items out of ordinary trash", "Reduce contamination by separating reusable components"],
        "disposal": "Use the local residual-waste stream or a dedicated drop-off for special items.",
        "environmental_impact": "Proper separation prevents hazardous or reusable materials from entering the wrong stream.",
        "common_mistakes": ["Putting batteries or chemicals in ordinary trash", "Assuming an item is recyclable from appearance alone", "Discarding reusable items without checking donation options"],
    },
}


def get_guidance(category: str) -> dict:
    key = category.lower()
    if key not in GUIDANCE:
        raise ValueError("Unsupported waste category")
    data = GUIDANCE[key]
    return {
        "category": key,
        "description": data["description"],
        "instructions": list(data["instructions"]),
        "disposal": data["disposal"],
        "environmental_impact": data["environmental_impact"],
        "common_mistakes": list(data["common_mistakes"]),
        "location_note": "Recycling rules and accepted materials vary by location. Check your local program.",
    }
