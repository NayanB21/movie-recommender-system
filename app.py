import pickle
import streamlit as st
import requests
from concurrent.futures import ThreadPoolExecutor
import gdown
import os

@st.cache_data
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=83b3eb7272e86cfe6cdcde44e8a90f7e&language=en-US"

    for _ in range(3):   # retry 3 times
        try:
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                poster_path = data.get("poster_path")

                if poster_path:
                    return "https://image.tmdb.org/t/p/w500" + poster_path

        except requests.exceptions.RequestException:
            pass

    return "https://upload.wikimedia.org/wikipedia/commons/6/65/No-Image-Placeholder.svg"

def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(enumerate(similarity[index]), key=lambda x: x[1], reverse=True)

    recommended_movie_names = []
    movie_ids = []

    for i in distances[1:6]:
        print("Movie ID:", movies.iloc[i[0]].movie_id)
        print(fetch_poster(movies.iloc[i[0]].movie_id))
        movie_ids.append(movies.iloc[i[0]].movie_id)
        recommended_movie_names.append(movies.iloc[i[0]].title)

    # fetch posters in parallel
    with ThreadPoolExecutor(max_workers=5) as executor:
        recommended_movie_posters = list(executor.map(fetch_poster, movie_ids))

    return recommended_movie_names, recommended_movie_posters


st.header('Movie Recommender System')
movies = pickle.load(open('movie_list.pkl','rb'))

file_id = "1VgcC9SZGcmt_0dCxqrZSpEbPBJ5cjzwN"

url = f"https://drive.google.com/uc?id={file_id}"

if not os.path.exists("similarity.pkl"):
    gdown.download(url, "similarity.pkl", quiet=False)

similarity = pickle.load(open("similarity.pkl", "rb"))


movie_list = movies['title'].values
selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movie_list
)

if st.button('Show Recommendation'):
    recommended_movie_names,recommended_movie_posters = recommend(selected_movie)
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.text(recommended_movie_names[0])
        st.image(recommended_movie_posters[0])
    with col2:
        st.text(recommended_movie_names[1])
        st.image(recommended_movie_posters[1])

    with col3:
        st.text(recommended_movie_names[2])
        st.image(recommended_movie_posters[2])
    with col4:
        st.text(recommended_movie_names[3])
        st.image(recommended_movie_posters[3])
    with col5:
        st.text(recommended_movie_names[4])
        st.image(recommended_movie_posters[4])




