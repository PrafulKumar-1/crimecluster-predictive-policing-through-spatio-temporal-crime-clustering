import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
import matplotlib.pyplot as plt
import datetime
import geopandas
from shapely.geometry import Point

# Generate synthetic crime data
def generate_crime_data(num_points=100):
    np.random.seed(42)  # for reproducibility
    latitudes = np.random.uniform(34.0, 34.1, num_points)
    longitudes = np.random.uniform(-118.3, -118.2, num_points)
    dates = [datetime.datetime(2023, 1, 1) + datetime.timedelta(days=i) for i in np.random.randint(0, 30, num_points)]
    crime_types = np.random.choice(['Theft', 'Assault', 'Vandalism'], num_points)

    df = pd.DataFrame({
        'latitude': latitudes,
        'longitude': longitudes,
        'date': dates,
        'crime_type': crime_types
    })
    return df

# Spatio-temporal clustering using DBSCAN
def spatio_temporal_clustering(df, eps_spatial=0.01, eps_temporal=7, min_samples=5):
    """
    Performs spatio-temporal clustering using DBSCAN.

    Args:
        df (pd.DataFrame): DataFrame with 'latitude', 'longitude', and 'date' columns.
        eps_spatial (float): Maximum spatial distance between two samples for them to be considered as in the same neighborhood.
        eps_temporal (int): Maximum temporal distance (in days) between two samples for them to be considered as in the same neighborhood.
        min_samples (int): The number of samples (or total weight) in a neighborhood for a point to be considered as a core point.

    Returns:
        pd.DataFrame: DataFrame with an additional 'cluster' column indicating the cluster assignment.
    """

    # Convert date to numerical representation (days since the earliest date)
    df['time_delta'] = (df['date'] - df['date'].min()).dt.days

    # Prepare the data for clustering
    X = df[['latitude', 'longitude', 'time_delta']].values

    # Apply DBSCAN clustering
    dbscan = DBSCAN(eps=eps_spatial, min_samples=min_samples)
    clusters = dbscan.fit_predict(X)

    # Add cluster labels to the DataFrame
    df['cluster'] = clusters

    return df

# Visualize the clusters
def visualize_clusters(df):
    """
    Visualizes the crime clusters on a map.

    Args:
        df (pd.DataFrame): DataFrame with 'latitude', 'longitude', and 'cluster' columns.
    """

    # Create a GeoDataFrame from the DataFrame
    geometry = [Point(xy) for xy in zip(df['longitude'], df['latitude'])]
    gdf = geopandas.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")

    # Plot the clusters
    fig, ax = plt.subplots(figsize=(10, 8))
    gdf.plot(ax=ax, column='cluster', legend=True, cmap='viridis')
    ax.set_title('Crime Clusters')
    ax.set_xlabel('Longitude')
    ax.set_ylabel('Latitude')
    plt.show()

# Main script execution
if __name__ == "__main__":
    # Generate synthetic crime data
    crime_data = generate_crime_data(num_points=150)

    # Perform spatio-temporal clustering
    clustered_data = spatio_temporal_clustering(crime_data.copy())

    # Visualize the clusters
    visualize_clusters(clustered_data.copy())

    # Print some info
    print(clustered_data.head())
    print(clustered_data['cluster'].value_counts())