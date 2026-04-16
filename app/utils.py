FIELD_LABELS = {
    "LotArea": "Lot size (sqft)",
    "OverallQual": "Overall quality (1-10)",
    "YearBuilt": "Year built",
    "YearRemodAdd": "Year renovated",
    "BsmtFinSF1": "Finished basement area (sqft)",
    "TotalBsmtSF": "Total basement area (sqft)",
    "FirstFlrSF": "First floor area (sqft)",
    "GrLivArea": "Living area (sqft)",
    "FullBath": "Number of full bathrooms",
    "GarageCars": "Garage capacity (cars)",
    "GarageArea": "Garage area (sqft)",
    "BsmtQual": "Basement quality",
}


FIELD_PLACEHOLDERS = {
    "LotArea": "e.g. 9000",
    "OverallQual": "Enter a value from 1 to 10",
    "YearBuilt": "e.g. 2005",
    "YearRemodAdd": "e.g. 2015",
    "BsmtFinSF1": "e.g. 500",
    "TotalBsmtSF": "e.g. 900",
    "FirstFlrSF": "e.g. 1200",
    "GrLivArea": "e.g. 1800",
    "FullBath": "e.g. 2",
    "GarageCars": "e.g. 2",
    "GarageArea": "e.g. 450",
    "BsmtQual": "Choose basement quality",
}


FIELD_INPUT_TYPES = {
    "LotArea": "number",
    "OverallQual": "number",
    "YearBuilt": "number",
    "YearRemodAdd": "number",
    "BsmtFinSF1": "number",
    "TotalBsmtSF": "number",
    "FirstFlrSF": "number",
    "GrLivArea": "number",
    "FullBath": "number",
    "GarageCars": "number",
    "GarageArea": "number",
    "BsmtQual": "select",
}


FIELD_ORDER = [
    "LotArea",
    "OverallQual",
    "YearBuilt",
    "YearRemodAdd",
    "BsmtFinSF1",
    "TotalBsmtSF",
    "FirstFlrSF",
    "GrLivArea",
    "FullBath",
    "GarageCars",
    "GarageArea",
    "BsmtQual",
]


BSMT_QUAL_OPTIONS = [
    "Po",
    "Fa",
    "TA",
    "Gd",
    "Ex",
]


BSMT_QUAL_LABELS = {
    "Po": "Poor",
    "Fa": "Fair",
    "TA": "Typical / Average",
    "Gd": "Good",
    "Ex": "Excellent",
}


def get_field_label(field_name: str) -> str:
    return FIELD_LABELS.get(field_name, field_name)


def get_field_placeholder(field_name: str) -> str:
    return FIELD_PLACEHOLDERS.get(field_name, "")


def get_field_input_type(field_name: str) -> str:
    return FIELD_INPUT_TYPES.get(field_name, "text")


def order_missing_fields(missing_fields: list[str]) -> list[str]:
    ordered = [field for field in FIELD_ORDER if field in missing_fields]
    remaining = [field for field in missing_fields if field not in FIELD_ORDER]
    return ordered + remaining


def get_missing_fields_for_ui(missing_fields: list[str]) -> list[dict]:
    ordered_fields = order_missing_fields(missing_fields)

    ui_fields = []
    for field in ordered_fields:
        item = {
            "name": field,
            "label": get_field_label(field),
            "placeholder": get_field_placeholder(field),
            "input_type": get_field_input_type(field),
        }

        if field == "BsmtQual":
            item["options"] = [
                {"value": code, "label": BSMT_QUAL_LABELS.get(code, code)}
                for code in BSMT_QUAL_OPTIONS
            ]

        ui_fields.append(item)

    return ui_fields