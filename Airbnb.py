import pandas as pd
import streamlit as st

st.set_page_config(page_title="Cristina Pérez-Carballo | Airbnb Dashboard", layout="wide")
st.markdown("""
    <style>
    .stApp {
        background-color: #B7D3F2;
    }

    section[data-testid="stSidebar"] {
        background-color: #AFAFDC;
    }

    h1, h2, h3 {
        color: #8A84E2;
    }

    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 2px solid #84AFE6;
        border-radius: 12px;
        padding: 10px;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv("airbnb.csv")
    df.columns = [c.strip().replace(";;", "") for c in df.columns]

    numeric_cols = [
        "price",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "calculated_host_listings_count",
        "availability_365",
        "number_of_reviews_ltm",
        "latitude",
        "longitude",
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(df["last_review"], errors="coerce")

    return df


def euro(value):
    if pd.isna(value):
        return "€0"
    return f"€{value:,.0f}"


df = load_data()

st.title("Cristina Pérez-Carballo")
st.markdown("### Airbnb Dashboard")
st.caption("Interactive dashboard built with Streamlit using the Airbnb dataset.")

with st.sidebar:
    st.header("Filters")

    neighbourhood_options = sorted(df["neighbourhood"].dropna().unique().tolist())
    room_type_options = sorted(df["room_type"].dropna().unique().tolist())

    selected_neighbourhoods = st.multiselect(
        "Neighbourhood",
        neighbourhood_options,
        default=neighbourhood_options[:8] if len(neighbourhood_options) > 8 else neighbourhood_options,
    )

    selected_room_types = st.multiselect(
        "Room type",
        room_type_options,
        default=room_type_options,
    )

    min_price = int(df["price"].min())
    max_price = int(df["price"].max())
    selected_price = st.slider(
        "Price range (€)",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, min(max_price, 400)),
    )

    selected_reviews = st.slider(
        "Minimum number of reviews",
        min_value=0,
        max_value=int(df["number_of_reviews"].max()),
        value=0,
    )

    st.markdown("---")
    st.info(
        "This dataset includes **room_type** but it does not include a specific **number of people / accommodates** column."
    )

filtered_df = df[
    df["neighbourhood"].isin(selected_neighbourhoods)
    & df["room_type"].isin(selected_room_types)
    & df["price"].between(selected_price[0], selected_price[1])
    & (df["number_of_reviews"] >= selected_reviews)
].copy()

st.markdown("---")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("Listings", f"{len(filtered_df):,}")
kpi2.metric("Average price", euro(filtered_df["price"].mean()) if len(filtered_df) else "€0")
kpi3.metric(
    "Average reviews/month",
    f"{filtered_df['reviews_per_month'].fillna(0).mean():.2f}" if len(filtered_df) else "0.00",
)
kpi4.metric(
    "Average availability",
    f"{filtered_df['availability_365'].mean():.0f} days" if len(filtered_df) else "0 days",
)

if filtered_df.empty:
    st.warning("No data available with the selected filters. Please change the filters in the sidebar.")
    st.stop()

st.subheader("Quick summary")
summary_left, summary_right = st.columns([2, 1])

with summary_left:
    st.dataframe(
        filtered_df[[
            "name",
            "neighbourhood",
            "room_type",
            "price",
            "number_of_reviews",
            "reviews_per_month",
            "availability_365",
        ]].head(20),
        use_container_width=True,
        hide_index=True,
    )

with summary_right:
    top_neighbourhood = (
        filtered_df.groupby("neighbourhood")["price"]
        .mean()
        .sort_values(ascending=False)
        .head(5)
    )
    st.write("**Top neighbourhoods by average price**")
    st.table(top_neighbourhood.reset_index().rename(columns={"price": "avg_price"}))


tab1, tab2 = st.tabs(["Overview", "Neighbourhood analysis"])

with tab1:
    st.markdown("### Main charts")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("**Graph 1: Listing type analysis**")
        room_type_counts = (
            filtered_df.groupby("room_type")
            .size()
            .reset_index(name="listings")
            .sort_values("listings", ascending=False)
            .set_index("room_type")
        )
        st.bar_chart(room_type_counts)
        st.caption("The dataset does not include a people/accommodates field, so this chart shows the distribution of listings by room type.")

    with chart_col2:
        st.markdown("**Graph 2: Average price by room type**")
        price_by_room = (
            filtered_df.groupby("room_type")["price"]
            .mean()
            .sort_values(ascending=False)
            .to_frame()
        )
        st.bar_chart(price_by_room)

    st.markdown("### Additional analysis")
    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        st.markdown("**Graph 3: Price vs number of reviews**")
        scatter_df = filtered_df[["number_of_reviews", "price"]].dropna()
        st.scatter_chart(scatter_df, x="number_of_reviews", y="price")

    with chart_col4:
        st.markdown("**Graph 4: Average minimum nights by room type**")
        nights_by_room = (
            filtered_df.groupby("room_type")["minimum_nights"]
            .mean()
            .sort_values(ascending=False)
            .to_frame()
        )
        st.bar_chart(nights_by_room)

with tab2:
    st.markdown("### Neighbourhood analysis")

    neigh_col1, neigh_col2 = st.columns(2)

    with neigh_col1:
        st.markdown("**Average price by neighbourhood**")
        neighbourhood_price = (
            filtered_df.groupby("neighbourhood")["price"]
            .mean()
            .sort_values(ascending=False)
            .head(10)
            .to_frame()
        )
        st.bar_chart(neighbourhood_price)

    with neigh_col2:
        st.markdown("**Reviews per month by neighbourhood**")
        neighbourhood_reviews = (
            filtered_df.groupby("neighbourhood")["reviews_per_month"]
            .mean()
            .sort_values(ascending=False)
            .head(10)
            .fillna(0)
            .to_frame()
        )
        st.bar_chart(neighbourhood_reviews)

    st.markdown("### Map")
    map_df = filtered_df[["latitude", "longitude"]].dropna().rename(
        columns={"latitude": "lat", "longitude": "lon"}
    )
    st.map(map_df, use_container_width=True)

with st.expander("Dataset notes"):
    st.write("In this section I will explain the main features of the dashboard. The sidebar allows the user to filter the data by neighbourhood, room type, price range and number of reviews. Once filters are applied, all the visualizations and metrics are updated according to what the user selcts.")
    st.write("At the top of the dashboard, key performance indicators (KPIs) summarize the dataset, including the number of listings, average price, average reviews per month and average availability.")
    st.write("The first tab presents general analysis, including the distribution of listings by room type, average price by room type, the relationship between price and number of reviews, and the average minimum nights required.")
    st.write("The second tab focuses on neighbourhood analysis, showing average price and reviews per month by neighbourhood, as well as a map with the geographical distribution of listings.")
    st.write("It is important to note that the dataset used does not include a variable representing the number of people (accommodates) per listing type. Therefore, the analysis related to listing type is based on the available 'room_type' variable (Meaning I couldn't do graph 1).")
    st.write("I also wanted to experiment with the colour pallette and researched other tools to know how to make these features :)")
