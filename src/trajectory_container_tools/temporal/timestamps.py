# coding=utf-8
from abc import ABC, abstractmethod
from copy import copy, deepcopy
from typing import Any, List, Optional, Tuple, Union

import numpy as np

from trajectory_container_tools.temporal.trajectory_timestamps_metadata import (
    RateMetric,
)


class TimestampCausalOrderingError(Exception):
    """Exception raised when a causal order violation is detected."""

    pass


class TimestampMissingError(Exception):
    """Exception raised when a timestamp is not in stamps but in stamps bound."""

    def __init__(self, timestamps: Optional[Union[int, np.integer, float, np.floating, list]] = None):
        if timestamps is not None and isinstance(timestamps, (int, np.integer, float, np.floating)):
            self.messages = f"{timestamps=} is not in stamps"
        else:
            self.messages = f"At least one value in timestamps is not in stamps"
        super().__init__(self.messages)


class TimestampOutOfBoundError(Exception):
    """Exception raised when a timestamp is outside the stamps bounds."""

    def __init__(self, timestamps: Optional[Union[int, np.integer, float, np.floating, list]] = None):
        if timestamps is not None and isinstance(timestamps, (int, np.integer, float, np.floating)):
            self.messages = f"{timestamps=} is out of stamps bounds"
        else:
            self.messages = f"At least one value in timestamps is out of stamps bounds"
        super().__init__(self.messages)


class Timestamps(ABC):
    """
    Abstract base class for timestamp management providing iteration and validation methods
    for processing timestamp arrays.

    The `Timestamps` class defines common logic for working with a one-dimensional NumPy array
    of positive timestamps. It supports iteration, indexing, and validation to ensure the
    timestamps are in logical and causal order. This class enforces basic constraints on the
    timestamps and provides methods for further processing.

    Concrete subclasses `TimestampsInt` and `TimestampsFloat` handle integer and
    floating-point timestamp data respectively.
    """

    _stamps: np.ndarray
    _delta_stamps: np.ndarray
    _forward_delta_stamps: np.ndarray
    _offending_indexs: list[int] = []
    _trajectory_len: int
    _iter_index: int = 0
    _single_source: bool

    @property
    @abstractmethod
    def _DTYPE(self) -> np.dtype:
        """Return the numpy dtype for this Timestamps variant."""
        ...

    @property
    @abstractmethod
    def _SCALAR_TYPES(self) -> tuple:
        """Return the acceptable scalar types for containment checks."""
        ...

    def __init__(
        self, stamps: Union[list, np.ndarray], single_source: bool = True
    ):
        """
        Initializes the Timestamps object with validation.

        :param stamps: A list or NumPy array containing timestamps.
        :raises ValueError: If the stamp array is empty or if any value is negative.
        """
        self._trajectory_len = len(stamps)
        if self._trajectory_len == 0:
            raise ValueError("[TCT error] stamps array is empty!")

        if np.min(stamps) < 0:
            raise ValueError("[TCT error] stamps must be positive values")

        assert isinstance(stamps, (list, np.ndarray)), (
            f"[TCT error] stamps must be a list or numpy array, got {type(stamps)}"
        )
        self._stamps = np.array(stamps, dtype=self._DTYPE)
        self._delta_stamps = compute_delta_timestamp(self._stamps)
        self._forward_delta_stamps = compute_forward_delta_timestamp(self._stamps)
        self._single_source = single_source

    @property
    def stamps(self) -> np.ndarray:
        return self._stamps

    @property
    def delta_stamps(self) -> np.ndarray:
        return self._delta_stamps

    @property
    def forward_delta_stamps(self) -> np.ndarray:
        return self._forward_delta_stamps

    def get_offending_stamps_index(self) -> list[int]:
        # (NICE TO HAVE) ToDo: add stability unit-test (ref task TCT-66)
        return self._offending_indexs

    @property
    def shape(self) -> Tuple:
        # (NICE TO HAVE) ToDo: assess if its still relevant now that there two dimensions
        #   to the Timestamps classs i.e., stamps and delta stamps
        return self._stamps.shape

    def __len__(self):
        return self._stamps.size

    def __iter__(self):
        self._iter_index = 0
        return self

    def __next__(self):
        if self._iter_index < self._trajectory_len:
            item = self[self._iter_index]
            self._iter_index += 1
            return item
        else:
            raise StopIteration

    def __getitem__(self, index):
        timestamps_at_t = deepcopy(self)
        for each_name in ["_stamps", "_delta_stamps", "_forward_delta_stamps"]:
            data_property = self.__getattribute__(each_name)
            data_value = data_property[index]
            timestamps_at_t.__setattr__(each_name, data_value)

        return timestamps_at_t

    def empty(self) -> "Timestamps":
        """
        Creates an empty copy of the current Timestamps object.

        :return: A new empty instance of Timestamps.
        """
        timestamps_empty = deepcopy(self)
        for each_name in ["_stamps", "_delta_stamps", "_forward_delta_stamps"]:
            timestamps_empty.__setattr__(each_name, np.array([], dtype=self._DTYPE))

        return timestamps_empty

    def __contains__(
        self,
        timestamp: Union[int, np.integer, float, np.floating, List, np.ndarray],
    ) -> bool:
        """
        Check whether a timestamp or collection of timestamps exists within the stored stamps.

        :param timestamp: A single timestamp, a list of timestamps, or a numpy array of
            timestamps to check against the internal collection of stamps.
        :return: A boolean indicating whether any of the given timestamps exist within
            the stored set of stamps.
        """
        assert isinstance(timestamp, self._SCALAR_TYPES) or (
            isinstance(timestamp, (list, np.ndarray))
            and isinstance(timestamp[0], self._SCALAR_TYPES)
        )
        mask = np.isin(timestamp, self._stamps, assume_unique=True)
        if isinstance(timestamp, self._SCALAR_TYPES):
            return np.any(mask)
        else:
            return mask[mask == True].size == len(timestamp)

    def get_indexes(
        self, timestamps: Union[int, float, np.integer, np.floating, List, np.ndarray]
    ) -> Union[int, List[int]]:
        """
        Determines the indexes of given timestamps in the internal storage.

        :param timestamps: A single timestamp or a list/array of timestamps to look up.
        :return: If `timestamps` is a single value and found, returns its index as
            an integer. If `timestamps` is a list or numpy array, returns a list of indexes.
        :raises TypeError: If the input type is not compatible.
        :raises TimestampMissingError: If the input is in bound but not in stamps.
        :raises TimestampOutOfBoundError: If the input is out of stamps bound.
        """
        if isinstance(timestamps, list):
            timestamps = np.array(timestamps, dtype=self._DTYPE)

        self._check_scalar_or_array(timestamps)

        if timestamps not in self:
            if self.is_timestamps_in_bounds(timestamps):
                raise TimestampMissingError(timestamps)
            else:
                raise TimestampOutOfBoundError(timestamps)

        if isinstance(timestamps, np.ndarray):
            mask = np.isin(timestamps, self._stamps, assume_unique=True)
            return np.squeeze(np.nonzero(mask)).tolist()
        else:
            mask = self._stamps == timestamps
            indice = int(np.squeeze(np.nonzero(mask)))
            return indice

    def min(self):
        return self.stamps.min()

    def max(self):
        return self.stamps.max()

    def is_timestamps_in_bounds(
        self, timestamps: Union[int, float, np.integer, np.floating, List, np.ndarray]
    ) -> bool:
        """
        Determines whether the provided timestamps are within the bounds of the stamps attribute.

        :param timestamps: The timestamps to be checked against the predefined bounds.
        :return: `True` if all the timestamps are within the predefined bounds,
            otherwise `False`.
        """
        if isinstance(timestamps, list):
            timestamps = np.array(timestamps, dtype=self._DTYPE)

        if isinstance(timestamps, np.ndarray):
            if timestamps.min() < self.min() or self.max() < timestamps.max():
                return False
            else:
                return True
        elif timestamps < self.min() or self.max() < timestamps:
            return False
        else:
            return True

    def get_nearest_stamp(
        self, timestamp, future: bool = True, include: bool = True
    ):
        """
        Finds the nearest available timestamp in the dataset based on the given criteria.

        :param timestamp: The reference timestamp to find the nearest match.
        :param future: Whether to find the nearest timestamp in the future (default) or the past.
        :param include: Whether to include the given timestamp itself as a valid match if
            it exists in 'Timestamps.stamps'. Defaults to True.
        :return: The nearest timestamp matching the criteria or None if no match is found.
        """
        if include and timestamp in self:
            return timestamp

        if future:
            return self.get_nearest_futur_stamp(timestamp)
        else:
            return self.get_nearest_past_stamp(timestamp)

    def get_nearest_futur_stamp(self, timestamp):
        """
        Finds the nearest next timestamp greater than the given input timestamp.

        :param timestamp: The input timestamp to compare against.
        :return: The nearest next timestamp greater than the input, or None if no such
                 timestamp exists.
        :raises IndexError: If timestamp has no next future stamp candidate in stamps.
        """
        assert isinstance(timestamp, self._SCALAR_TYPES)
        try:
            mask = timestamp < self._stamps
            nearest_futur_stamp = self._nearest_stamp(mask)
        except IndexError as e:
            raise IndexError(
                f"{timestamp=} as no nearest futur candidat stamp in Timestamps object"
            )
        return nearest_futur_stamp

    def get_nearest_past_stamp(self, timestamp):
        """
        Finds the nearest previous timestamp i.e., the one that is strictly less than the given one.

        :param timestamp: The timestamp to compare against.
        :return: The nearest previous timestamp, or None if no such timestamp exists.
        :raises IndexError: If timestamp has no next past stamp candidate in stamps.
        """
        assert isinstance(timestamp, self._SCALAR_TYPES)
        try:
            mask = timestamp > self._stamps
            nearest_past_stamp = self._nearest_stamp(mask, future=False)
        except IndexError as e:
            raise IndexError(
                f"{timestamp=} as no nearest past candidat stamp in Timestamps object"
            )
        return nearest_past_stamp

    def _nearest_stamp(
        self, mask: bool | np.ndarray[Any, np.dtype[bool]], future=True
    ):
        nearest_index = np.squeeze(np.nonzero(mask))

        # Only pick the first
        if nearest_index.size > 1:
            if future:
                nearest_index = nearest_index[0]
            else:
                nearest_index = nearest_index[-1]

        if nearest_index.size == 1 and self._stamps.size > 0:
            return self._convert_stamp_scalar(np.squeeze(self._stamps[nearest_index]))
        else:
            raise IndexError

    @abstractmethod
    def _convert_stamp_scalar(self, value):
        """Convert a numpy scalar stamp value to the appropriate Python scalar type."""
        ...

    @abstractmethod
    def _check_scalar_or_array(self, value):
        """Validate that a value is a compatible scalar or array type."""
        ...

    def __str__(self):
        out_sp = " " * 0
        in_sp = " " * 3
        repr_str = f"\n{self.__class__.__name__}(\n"
        for k in ["stamps", "delta_stamps", "forward_delta_stamps"]:
            repr_str += f"{out_sp}{in_sp}{k}: "
            v = self.__getattribute__(k)
            if k == "delta_stamps" and v.size > 1:
                range_str = f"range {np.min(v[1:])} ←→ {np.max(v[1:])}"
            elif v.size > 0:
                range_str = f"range {np.min(v)} ←→ {np.max(v)}"
            else:
                range_str = "empty"
            repr_str += f"shape {v.shape} {range_str}\n"
        if self._single_source:
            if len(self) > 1:
                repr_str += (
                    f"{out_sp}{in_sp}frequency: {self.compute_frequency_metric()}\n"
                )
        else:
            repr_str += f"{out_sp}{in_sp}frequency: n.a. (aggregate multiple sources)\n"
        repr_str += f"{out_sp})"
        return repr_str

    def causal_ordering_sanity_check(
        self,
        show_offending_in_nanoseconds: bool = True,
        fail_causal_ordering_violation=True,
    ) -> List[int]:
        """
        Performs a sanity check for causal ordering based on timestamps of events.

        :param show_offending_in_nanoseconds: Whether to display offending timestamps in
          nanoseconds or (seconds, nanoseconds ), default is True.
        :param fail_causal_ordering_violation:
        :return: A list of integers representing IDs of events that violate causal ordering.
        """
        self._offending_indexs = validate_timestamps_ordering(
            self, show_offending_in_nanoseconds, fail_causal_ordering_violation
        )

        return self._offending_indexs

    @abstractmethod
    def compute_frequency_metric(self) -> RateMetric:
        """
        Computes a frequency metric based on instantaneous rates derived from timestamp delta.

        :return: An instance of `RateMetric` containing rates statistical properties.
        """
        ...

    def _compute_frequency_metric_from_rates(self, instantaneous_rates: np.ndarray) -> RateMetric:
        """
        Computes a RateMetric from pre-computed instantaneous rates.

        :param instantaneous_rates: Array of instantaneous rate values in Hz.
        :return: An instance of `RateMetric` containing rates statistical properties.
        """
        if not self._single_source:
            raise ValueError(
                "This Timestamps object as been flagged as containing data originating from "
                "multiple sources (e.g., recorded stamps from more than one topic) so it make "
                "no sense to compute frequency metric."
            )

        if instantaneous_rates.size == 0:
            return RateMetric(
                mean_hz=None,
                median_hz=None,
                std_hz=None,
                min_hz=None,
                max_hz=None,
            )

        if instantaneous_rates.size == 1:
            return RateMetric(
                mean_hz=instantaneous_rates[0],
                median_hz=instantaneous_rates[0],
                std_hz=0,
                min_hz=instantaneous_rates[0],
                max_hz=instantaneous_rates[0],
            )

        return RateMetric(
            mean_hz=np.mean(instantaneous_rates),
            median_hz=np.median(instantaneous_rates),
            std_hz=np.std(instantaneous_rates),
            min_hz=np.min(instantaneous_rates),
            max_hz=np.max(instantaneous_rates),
        )


class TimestampsInt(Timestamps):
    """
    Handles integer timestamp management aligned with ROS time format (nanoseconds)
    without requiring rclpy.

    The `TimestampsInt` class is designed to work with a one-dimensional NumPy array of positive
    integer timestamps in nanosecond format.
    """

    @property
    def _DTYPE(self) -> np.dtype:
        return np.dtype(int)

    @property
    def _SCALAR_TYPES(self) -> tuple:
        return (int, np.integer)

    def _convert_stamp_scalar(self, value):
        return int(value)

    def _check_scalar_or_array(self, value):
        _check_precondition_nanoseconds_are_integers(value)

    def seconds_nanoseconds(self, key) -> Tuple[int, int]:
        """
        Converts the value associated with the given key into seconds and nanoseconds.

        :param key: The key whose associated value will be converted to seconds and
            nanoseconds.
        :return: A tuple containing two integers, where the first integer represents
            seconds and the second represents nanoseconds.
        """
        return to_seconds_nanoseconds(self.stamps[key])

    def compute_frequency_metric(self) -> RateMetric:
        """
        Computes a frequency metric based on instantaneous rates derived from timestamp delta.

        :return: An instance of `RateMetric` containing rates statistical properties.
        """
        if not self._single_source:
            raise ValueError(
                "This Timestamps object as been flagged as containing data originating from "
                "multiple sources (e.g., recorded stamps from more than one topic) so it make "
                "no sense to compute frequency metric."
            )

        # Compute instantaneous rates in Hz
        instantaneous_rates: np.ndarray = 1.0 / to_seconds(self._delta_stamps[1:])
        return self._compute_frequency_metric_from_rates(instantaneous_rates)


class TimestampsFloat(Timestamps):
    """
    Handles floating-point timestamp management for trajectory data from sources
    such as CSV files where timestamps are in seconds as float32 or float64.

    The `TimestampsFloat` class is designed to work with a one-dimensional NumPy array of
    positive floating-point timestamps.
    """

    @property
    def _DTYPE(self) -> np.dtype:
        return np.dtype(np.float64)

    @property
    def _SCALAR_TYPES(self) -> tuple:
        return (int, np.integer, float, np.floating)

    def _convert_stamp_scalar(self, value):
        return float(value)

    def _check_scalar_or_array(self, value):
        if isinstance(value, np.ndarray):
            assert np.issubdtype(value.dtype, np.floating) or np.issubdtype(value.dtype, np.integer)
        else:
            assert isinstance(value, (int, np.integer, float, np.floating))

    def compute_frequency_metric(self) -> RateMetric:
        """
        Computes a frequency metric based on instantaneous rates derived from timestamp delta.

        :return: An instance of `RateMetric` containing rates statistical properties.
        """
        if not self._single_source:
            raise ValueError(
                "This Timestamps object as been flagged as containing data originating from "
                "multiple sources (e.g., recorded stamps from more than one topic) so it make "
                "no sense to compute frequency metric."
            )

        # Compute instantaneous rates in Hz (delta_stamps are already in seconds for float)
        instantaneous_rates: np.ndarray = 1.0 / self._delta_stamps[1:]
        return self._compute_frequency_metric_from_rates(instantaneous_rates)


def create_timestamps(
    stamps: Union[list, np.ndarray], single_source: bool = True
) -> Timestamps:
    """Factory function to create the appropriate Timestamps subclass based on data type.

    If the input contains floating-point data, a `TimestampsFloat` is returned.
    If the input contains integer data, a `TimestampsInt` is returned.

    :param stamps: A list or NumPy array containing timestamps.
    :param single_source: Whether timestamps originate from a single source.
    :return: An instance of `TimestampsInt` or `TimestampsFloat`.
    """
    if isinstance(stamps, np.ndarray):
        if np.issubdtype(stamps.dtype, np.floating):
            return TimestampsFloat(stamps, single_source=single_source)
        else:
            return TimestampsInt(stamps, single_source=single_source)
    elif isinstance(stamps, list) and len(stamps) > 0:
        if isinstance(stamps[0], (float, np.floating)):
            return TimestampsFloat(stamps, single_source=single_source)
        else:
            return TimestampsInt(stamps, single_source=single_source)
    else:
        return TimestampsInt(stamps, single_source=single_source)


def validate_timestamps_ordering(
    timestamp_object: Timestamps,
    show_offending_in_nanoseconds: bool = True,
    fail_causal_ordering_violation=True,
) -> List[int]:
    """Checks the causal order of timestamps in the given data container to ensure they are
    monoticaly increasing.

    This sanity check function validates that each timestamp in the timestamp array is less
    than the next timestamp. If a causal order violation is detected, the function identifies
    and reports the offending timestamps and raises an TimestampCausalOrderingError error.

    Usage example:

    >>> mock_trajectory_timestamp_object: Timestamps
    >>> offending_index = validate_timestamps_ordering(mock_trajectory_timestamp_object)
    >>> # TimestampCausalOrderingError: Timestamp causal ordering violations:
    >>> #     Number of offending timestamps 4/3409
    >>> #
    >>> #     Offending timestamps:
    >>> #     ——————————————————————————————————————————————————————————————————————————————
    >>> #                   nanoseconds [  T  ]                          nanoseconds [ T+1 ]
    >>> #     ——————————————————————————————————————————————————————————————————————————————
    >>> #           1711047163876963111 [  302]     !<                             0 [  303]
    >>> #                             0 [  303]     !<                             0 [  304]
    >>> #           1711047175850442468 [  631]     !<                             0 [  632]
    >>> #           1711047237203461717 [ 3334]     !<                             0 [ 3335]
    >>> #
    >>> #     Rosbag timestamps metadate:
    >>> #     ——————————————————————————————————————————————————————————————————————————————
    >>> #                             nanoseconds    ( seconds nanoseconds )
    >>> #           start:    1711047156311350031    (1711047156, 311350031)
    >>> #           stop:     1711047241134490773    (1711047241, 134490773)
    >>> #       duration:             84823140742
    >>> #     ——————————————————————————————————————————————————————————————————————————————
    >>> assert len(offending_index) == 4

    :param timestamp_object: A Timestamps object fill with trajectory stamps.
    :param show_offending_in_nanoseconds: Display in nanosecond or ( seconds nanoseconds ).
     Default nanoseconds
    :param fail_causal_ordering_violation:
    :return: The list of offending timestamps indexes.
    :raises TimestampCausalOrderingError: Raises an TimestampCausalOrderingError if the
     "timestamps" array is empty or if any timestamp violates the causal ordering.
    """
    offending_idx = []
    offending_ts = ""
    for ts_idx in np.arange(start=1, stop=len(timestamp_object)):
        previous_timestamp = timestamp_object.stamps[ts_idx - 1]
        current_timestamp = timestamp_object.stamps[ts_idx]

        try:
            assert previous_timestamp < current_timestamp
        except AssertionError:
            if not show_offending_in_nanoseconds and isinstance(timestamp_object, TimestampsInt):
                previous_timestamp = to_seconds_nanoseconds(previous_timestamp)
                current_timestamp = to_seconds_nanoseconds(current_timestamp)
            offending_idx.append(ts_idx)
            offending_ts += (
                f"    {str(previous_timestamp):>25} [{ts_idx - 1:>5}]     !<     "
                f"{str(current_timestamp):>25} [{ts_idx:>5}]\n"
            )

    if len(offending_idx) > 0:
        if show_offending_in_nanoseconds:
            timestamp_display = "nanoseconds"
        else:
            timestamp_display = "( seconds nanoseconds )"
        offending_ts_header = (
            f"    {'—' * 78}\n"
            f"    {timestamp_display:>25} [  T  ]            {timestamp_display:>25} [ T+1 ]\n"
            f"    {'—' * 78}"
        )

        if isinstance(timestamp_object, TimestampsInt):
            metadata_str = (
                f"    Rosbag timestamps metadate:\n"
                f"    {'—' * 78}\n"
                f"                            nanoseconds    ( seconds nanoseconds )\n"
                f"          start: {timestamp_object[0].stamps:>22}  "
                f"{str(timestamp_object.seconds_nanoseconds(0)):>25} \n"
                f"          stop:  {timestamp_object[-1].stamps:>22}  "
                f"{str(timestamp_object.seconds_nanoseconds(-1)):>25} \n"
                f"      duration:  "
                f"{(timestamp_object[-1].stamps - timestamp_object[0].stamps):>22}  \n"
                f"    {'—' * 78}\n"
            )
        else:
            metadata_str = (
                f"    Timestamps metadata:\n"
                f"    {'—' * 78}\n"
                f"          start: {timestamp_object[0].stamps:>22}\n"
                f"          stop:  {timestamp_object[-1].stamps:>22}\n"
                f"      duration:  "
                f"{(timestamp_object[-1].stamps - timestamp_object[0].stamps):>22}\n"
                f"    {'—' * 78}\n"
            )

        error_msg = (
            f"Timestamp causal ordering violations:\n"
            f"    Number of offending timestamps {len(offending_idx)}/"
            f"{len(timestamp_object)}\n\n"
            f"    Offending timestamps:\n"
            f"{offending_ts_header}\n"
            f"{offending_ts}\n"
            f"{metadata_str}"
        )

        if fail_causal_ordering_violation:
            raise TimestampCausalOrderingError(error_msg)

    return offending_idx


def to_seconds_nanoseconds(
    nanoseconds: Union[int, np.ndarray[int, np.dtype[int]]],
) -> Tuple[
    Union[int, np.ndarray[int, np.dtype[int]]],
    Union[int, np.ndarray[int, np.dtype[int]]],
]:
    """Get timestamp(s) as separate seconds and nanoseconds components.

    Output is compatible with the ROS2 time (seconds nanoseconds) format

    Note: Input are required to be an integer or an array of integer for numerical stability.
    For example, the following input np.array([1711038330132760208], dtype=np.float64) actualy
    truncate the last two digit which would result in the nanosecond part being returned with a
    numerical error (i.e., 132760320) instead of the expected value 132760208.

    :returns: 2-tuple seconds and nanoseconds
    :raises TypeError: If the input is not an integer or a numpy array of integers.
    """
    _check_precondition_nanoseconds_are_integers(nanoseconds)
    NANOSECONDS_CONVERSION_CONSTANT = 10**9
    sec, ns = divmod(nanoseconds, NANOSECONDS_CONVERSION_CONSTANT)
    return sec, ns


def to_seconds(
    nanoseconds: Union[int, np.ndarray[int, np.dtype[int]]],
) -> Union[float, np.ndarray[int, np.dtype[int]]]:
    """Convert timestamp(s) in nanosecond to seconds.

    :returns: Timestamp converted in second
    :raises TypeError: If the input is not an integer or a numpy array of integers.
    """
    _check_precondition_nanoseconds_are_integers(nanoseconds)
    SECONDS_CONVERSION_CONSTANT = 1e9
    return nanoseconds / SECONDS_CONVERSION_CONSTANT


def compute_delta_timestamp(
    time_space: np.ndarray, prepend_zero: bool = True
) -> np.ndarray:
    """Compute the delta timestamps from a given 1D array of time points.

    This function calculates the differences between successive elements in a 1D NumPy array.
    Optionally, it can prepend a zero to the resulting array to return an array of same length
    as the one given as intput.

    :param time_space: 1D NumPy array containing time points.
    :param prepend_zero: Whether to prepend a zero at the beginning of the resulting
        delta timestamps. Defaults to True.
    :return: A NumPy array containing the calculated delta timestamps.
    """
    assert time_space.ndim == 1
    if prepend_zero:
        delta_time = np.ediff1d(time_space, to_begin=0)
    else:
        delta_time = np.ediff1d(time_space)
    return delta_time


def compute_forward_delta_timestamp(time_space: np.ndarray) -> np.ndarray:
    """Compute the next-interval duration for each timestamp.

    The value at index ``k`` is ``time_space[k + 1] - time_space[k]``. Since
    there is no interval after the final timestamp, the final value repeats the
    preceding interval. A one-element input returns zero; an empty input returns
    an empty array of the input dtype.
    """
    assert time_space.ndim == 1
    if time_space.size == 0:
        return np.array([], dtype=time_space.dtype)
    if time_space.size == 1:
        return np.zeros_like(time_space)

    forward_delta_time = np.empty_like(time_space)
    forward_delta_time[:-1] = time_space[1:] - time_space[:-1]
    forward_delta_time[-1] = forward_delta_time[-2]
    return forward_delta_time


def _check_precondition_nanoseconds_are_integers(
    nanoseconds: Union[int, float, np.ndarray],
) -> None:
    """Validates that the input `nanoseconds` is of integer types or a numpy array of integers.

    :param nanoseconds: The input value to validate.
    :return: None.
    :raises TypeError: If the input is not an integer or a numpy array of integers.
    """
    try:
        if isinstance(nanoseconds, np.ndarray):
            assert np.issubdtype(nanoseconds.dtype, np.integer)
        else:
            assert isinstance(nanoseconds, (int, np.integer))
    except AssertionError:
        raise TypeError("Input must be an integer or a numpy array or intergers")
    return None
