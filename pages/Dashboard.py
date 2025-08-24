import streamlit as st
import pandas as pd
import seaborn as sns
import plotly.express as px

st.set_page_config(layout="wide")

page_bg_style = """
<style>
/* Entire background */
.stApp {
    background-image: linear-gradient(to right top, #051937, #004d7a, #008793, #00bf72, #a8eb12);
    background-size: cover;
    background-attachment: fixed;
    color: white;
}

/* Change header and text color */
h1, h2, h3, h4, h5, h6, p, label {
    color: white !important;
}

/* Sidebar background and text */
[data-testid="stSidebar"] {
    background-color: rgba(0, 0, 0, 0.7);
    color: white;
}
</style>
"""
st.markdown(page_bg_style, unsafe_allow_html=True)

st.title("Netflix Dashboard")
st.write('This is a dashboard for analyzing the Netflix dataset.')
data=pd.read_csv('netflix_titles.csv')


data.dropna(subset=['rating'],inplace=True)
data.dropna(subset=['duration'],inplace=True)
data.dropna(subset=['date_added'],inplace=True)
data.dropna(subset=['cast'],inplace=True)
cols_to_drop=['director']
data=data.drop(columns=cols_to_drop)
data.dropna(subset=['country'],inplace=True)

st.dataframe(data)


# Sidebar filters
st.sidebar.header("Filter Options")

type_filter = st.sidebar.multiselect("Select Type", options=data['type'].unique(), default=data['type'].unique())
# Explode multiple countries
all_countries = data['country'].dropna().str.split(', ').explode().unique()
country_filter = st.sidebar.multiselect("Select Country", options=sorted(all_countries), default=['United States'])

min_year = int(data['release_year'].min())
max_year = int(data['release_year'].max())
year_filter = st.sidebar.slider("Select Release Year Range", min_value=min_year, max_value=max_year, value=(min_year, max_year))

# Apply filters
filtered_data = data[
    (data['type'].isin(type_filter)) &
    (data['country'].str.contains('|'.join(country_filter))) &
    (data['release_year'].between(*year_filter))
]

#Genere breakdown by type
data_sunburst = filtered_data[['type', 'listed_in']].dropna()
data_sunburst = data_sunburst.assign(genre=data_sunburst['listed_in'].str.split(', ')).explode('genre')
if not data_sunburst.empty:
    fig = px.sunburst(data_sunburst, 
                  path=['type', 'genre'], 
                  title='Netflix Content Breakdown by Type and Genre')
st.plotly_chart(fig)

#Content type
type_counts = filtered_data['type'].value_counts()

if not type_counts.empty:
    fig = px.pie(values=type_counts.values, 
             names=type_counts.index, 
             hole=0.5,
             title='Netflix Content Type Distribution')
st.plotly_chart(fig)


#Top 10 countries netflix content
country_counts = filtered_data['country'].dropna().str.split(', ').explode().value_counts().head(10)
if not country_counts.empty:
    fig = px.bar(x=country_counts.index,
             y=country_counts.values,
             labels={'x': 'Country', 'y': 'Number of Titles'},
             title='Top 10 Countries with Most Netflix Titles')
st.plotly_chart(fig)


#Top 10 Generes on netflix
genre_counts = filtered_data['listed_in'].dropna().str.split(', ').explode().value_counts().head(10)
if not genre_counts.empty:
    fig = px.bar(x=genre_counts.index,
             y=genre_counts.values,
             labels={'x': 'Genre', 'y': 'Number of Titles'},
             title='Top 10 Most Common Genres on Netflix')
st.plotly_chart(fig)



#Content added by year
content_by_year = filtered_data['release_year'].value_counts().sort_index()
if not content_by_year.empty:
    fig = px.bar(x=content_by_year.index, y=content_by_year.values, 
                 title='Number of Netflix Titles Released by Year',
                 labels={'x': 'Release Year', 'y': 'Number of Titles'})
st.plotly_chart(fig)

#Content count by country
country_counts = filtered_data['country'].value_counts().reset_index()
country_counts.columns = ['country', 'count']
if not country_counts.empty:
    fig = px.choropleth(country_counts, locations='country', locationmode='country names',
                        color='count', hover_name='country', 
                        color_continuous_scale=px.colors.sequential.Plasma,
                        title='Netflix Content Count by Country')
st.plotly_chart(fig)


#Scatter plot of movie duration vs. release year (requires duration preprocessing)
movies_data = filtered_data[filtered_data['type'] == 'Movie'].copy()
movies_data['duration_minutes'] = movies_data['duration'].str.replace(' min', '').astype(int)
if not movies_data.empty:
    fig = px.scatter(movies_data, x='release_year', y='duration_minutes', 
                     title='Movie Duration vs. Release Year',
                     hover_data=['title'])
st.plotly_chart(fig)


#Content by country and type
if not filtered_data.empty:
    fig = px.treemap(filtered_data, path=[px.Constant("Netflix"), 'country', 'type'], 
                     title='Netflix Content Distribution by Country and Type')
st.plotly_chart(fig)

