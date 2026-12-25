from sklearn.neighbors import KDTree
import numpy as np

class SpacialQueries:
    def __init__(self, gps_tracks):
        self.meters_per_degree_of_latitude = 111_320

        self.points_degrees = np.concatenate(gps_tracks) if len(gps_tracks) else np.empty((0, 2))
        self.mean_lat_degrees = self.points_degrees[:, 0].mean()

        self.points_meters = self.__degrees_to_meters(self.points_degrees)
        
        lengths = [len(gps_track) for gps_track in gps_tracks]
        self.track_ids = np.repeat(np.arange(len(gps_tracks)), lengths)
        self.tree = KDTree(self.points_meters, leaf_size=40, metric='euclidean')

    def __degrees_to_meters(self, points_degrees):
        points_meters = np.empty_like(self.points_degrees)
        points_meters[:, 0] = points_degrees[:, 0] * self.meters_per_degree_of_latitude
        points_meters[:, 1] = points_degrees[:, 1] * self.meters_per_degree_of_latitude * np.cos(np.radians(self.mean_lat_degrees))

        return points_meters

    def get_neighborhood_size(self, lat, lon, radius_meters):
        query_point_degrees = np.array([[lat, lon]])
        query_point_meters = self.__degrees_to_meters(query_point_degrees)
        return self.tree.query_radius(query_point_meters, r=radius_meters, count_only=True)
        

    def get_unique_neighborhood_size(self, lat, lon, radius_meters):
        query_point_degrees = np.array([[lat, lon]])
        query_point_meters = self.__degrees_to_meters(query_point_degrees)
        neighbor_indices = self.tree.query_radius(query_point_meters, r=radius_meters)
        track_ids = self.track_ids[neighbor_indices]

        return np.unique(track_ids).size
