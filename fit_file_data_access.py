from fitparse import FitFile
from pathlib import Path
import numpy as np


class FitfileDataAccess:
    def __init__(self, fit_file_path: Path):
        self.fit_file_path = fit_file_path
        self.fit_file = None
        self.gps_records = None

    def __load_fit_file(self):
        if self.fit_file is None:
            self.fit_file = FitFile(self.fit_file_path)

    def __semicircles_to_degrees(self, semicircles):
        return semicircles * (180 / 2**31)

    def __load_gps_records(self):
        if self.gps_records is not None:
            return
        
        self.__load_fit_file()

        gps_records = []
        messages = self.fit_file.get_messages("record")
        for message in messages:
            lat_semicircles = message.get_value("position_lat")
            lon_semicircles = message.get_value("position_long")

            if lat_semicircles is None or lon_semicircles is None:
                continue

            lat_degrees = self.__semicircles_to_degrees(lat_semicircles)
            lon_degrees = self.__semicircles_to_degrees(lon_semicircles)
            gps_records.append((lat_degrees, lon_degrees))

        self.gps_records = np.array(gps_records, dtype=float).reshape(-1, 2)

    def get_first_lat_lon(self):
        """
        Returns the lat and lon of the first gps record as a tuple.
        """
        self.__load_gps_records()
        if len(self.gps_records) == 0:
            return (None, None)

        return tuple(self.gps_records[0])

    def get_last_lat_lon(self):
        """
        Returns the lat and lon of the last gps record as a tuple.
        """
        self.__load_gps_records()
        if len(self.gps_records) == 0:
            return (None, None)

        return tuple(self.gps_records[-1])

    def get_gps_track(self):
        """
        Returns a (N, 2) numpy array containing N gps records.
        """
        self.__load_gps_records()
        return self.gps_records
