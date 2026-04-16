import requests
import streamlit as st

from app.utils import (
    get_field_label,
    get_field_placeholder,
    get_missing_fields_for_ui,
    BSMT_QUAL_LABELS,
)

API_URL = "http://127.0.0.1:8000/predict"


st.set_page_config(
    page_title="AI Real Estate Agent",
    page_icon="🏠",
    layout="centered",
)

st.title("🏠 AI Real Estate Agent")
st.write("Describe the property in your own words, and the app will estimate its price.")


if "original_query" not in st.session_state:
    st.session_state.original_query = ""

if "last_response" not in st.session_state:
    st.session_state.last_response = None

if "missing_fields" not in st.session_state:
    st.session_state.missing_fields = []

if "manual_values" not in st.session_state:
    st.session_state.manual_values = {}

if "final_query" not in st.session_state:
    st.session_state.final_query = ""


def call_api(query_text: str):
    try:
        response = requests.post(API_URL, json={"query": query_text}, timeout=60)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def build_followup_query(original_query: str, manual_values: dict) -> str:
    parts = [original_query.strip(), "\n\nAdditional property details:"]

    field_sentences = []

    for field, value in manual_values.items():
        if value is None or value == "":
            continue

        if field == "LotArea":
            field_sentences.append(f"Lot area is {value} square feet.")
        elif field == "OverallQual":
            field_sentences.append(f"Overall quality is {value} out of 10.")
        elif field == "YearBuilt":
            field_sentences.append(f"The house was built in {value}.")
        elif field == "YearRemodAdd":
            field_sentences.append(f"The house was remodeled in {value}.")
        elif field == "BsmtFinSF1":
            field_sentences.append(f"Finished basement area is {value} square feet.")
        elif field == "TotalBsmtSF":
            field_sentences.append(f"Total basement area is {value} square feet.")
        elif field == "FirstFlrSF":
            field_sentences.append(f"First floor area is {value} square feet.")
        elif field == "GrLivArea":
            field_sentences.append(f"Living area is {value} square feet.")
        elif field == "FullBath":
            field_sentences.append(f"There are {value} full bathrooms.")
        elif field == "GarageCars":
            field_sentences.append(f"The garage fits {value} cars.")
        elif field == "GarageArea":
            field_sentences.append(f"Garage area is {value} square feet.")
        elif field == "BsmtQual":
            readable = BSMT_QUAL_LABELS.get(value, value)
            field_sentences.append(f"Basement quality is {readable}.")
        else:
            field_sentences.append(f"{field} is {value}.")

    parts.extend(field_sentences)
    return " ".join(parts)


def render_prediction(response_data: dict):
    prediction = response_data.get("prediction") or {}
    interpretation = response_data.get("interpretation") or {}

    predicted_price = prediction.get("predicted_price")
    summary = interpretation.get("summary")
    drivers = interpretation.get("drivers", [])
    caution = interpretation.get("caution")

    st.success("Prediction completed successfully.")

    if predicted_price is not None:
        st.metric("Estimated Price", f"${predicted_price:,.0f}")

    if summary:
        st.subheader("Interpretation")
        st.markdown(f"<div style='font-size:18px; line-height:1.7;'>{summary}</div>", unsafe_allow_html=True)


    if drivers:
        st.subheader("What may be driving the estimate")
        for driver in drivers:
            st.write(f"- {driver}")

    if caution:
        st.info(caution)


query = st.text_area(
    "Describe the property",
    placeholder="Example: A house built in 2005, remodeled in 2015, on a 9000 sqft lot. It has overall quality 7, 500 sqft finished basement, 900 sqft total basement, 1200 sqft first floor area, 1800 sqft living area, 2 full bathrooms, a 2-car garage with 450 sqft, and a good basement.",
    height=180,
)

if st.button("Estimate Price", use_container_width=True):
    if not query.strip():
        st.warning("Please enter a property description first.")
    else:
        st.session_state.original_query = query.strip()
        st.session_state.manual_values = {}
        st.session_state.final_query = ""
        data, error = call_api(st.session_state.original_query)

        if error:
            st.error(f"Could not connect to the API: {error}")
        else:
            st.session_state.last_response = data
            st.session_state.missing_fields = (
                data.get("extraction", {}).get("missing_fields", [])
            )

if st.session_state.last_response:
    response_data = st.session_state.last_response
    status = response_data.get("status")

    if status == "incomplete":
        st.warning(response_data.get("message", "More information is needed."))

        missing_fields = st.session_state.missing_fields
        ui_fields = get_missing_fields_for_ui(missing_fields)

        st.subheader("Please fill the missing details")

        with st.form("missing_fields_form"):
            form_values = {}

            for field_info in ui_fields:
                name = field_info["name"]
                label = field_info["label"]
                placeholder = field_info["placeholder"]
                input_type = field_info["input_type"]

                if name == "BsmtQual":
                    options = [opt["value"] for opt in field_info.get("options", [])]
                    format_map = {
                        opt["value"]: opt["label"] for opt in field_info.get("options", [])
                    }

                    selected = st.selectbox(
                        label,
                        options=options,
                        format_func=lambda x: format_map.get(x, x),
                    )
                    form_values[name] = selected

                elif name in ["OverallQual", "YearBuilt", "YearRemodAdd", "FullBath"]:
                    value = st.number_input(
                        label,
                        min_value=0,
                        step=1,
                        placeholder=placeholder,
                    )
                    form_values[name] = int(value)

                else:
                    value = st.number_input(
                        label,
                        min_value=0.0,
                        step=1.0,
                        placeholder=placeholder,
                    )
                    form_values[name] = float(value)

            submitted = st.form_submit_button("Submit Missing Details", use_container_width=True)

        if submitted:
            st.session_state.manual_values = form_values
            combined_query = build_followup_query(
                st.session_state.original_query,
                st.session_state.manual_values,
            )
            st.session_state.final_query = combined_query

            data, error = call_api(combined_query)

            if error:
                st.error(f"Could not connect to the API: {error}")
            else:
                st.session_state.last_response = data

                if data.get("status") == "success":
                    render_prediction(data)
                else:
                    st.error("The app still needs more details. Please check your inputs.")

    elif status == "success":
        render_prediction(response_data)

    elif status == "error":
        st.error(response_data.get("message", "Something went wrong."))