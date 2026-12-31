from nepali import number
from nepali.date_converter import converter
from nepali.timezone import now

from .utils import to_nepalidatetime


class HumanizeDateTime:
    """
    HumanizeDate converts NepaliDateTime to nepali human readable form
    """

    __past_text = "अघि"
    __future_text = "पछि"
    __now_text = "भर्खरै"
    __year_text = "वर्ष"
    __month_text = "महिना"
    __day_text = "दिन"
    __hour_text = "घण्टा"
    __minute_text = "मिनेट"
    __second_text = "सेकेन्ड"

    def __init__(self, datetime_obj, **kwargs):
        """
        initializes humanize class
        datetime_obj: python datetime object to be humanized
        threshold (kwargs): threshold to be humanize
        format (kwargs): format to display behind threshold
        """
        self.datetime_obj = to_nepalidatetime(datetime_obj)

        self.threshold = kwargs.get("threshold")
        self.format = kwargs.get("format")

        # seconds after from now to datetime_obj
        self.seconds = 0

        # completed nepali months between now and datetime_obj
        self.months = 0

    def __calc_seconds(self):
        """calculates total seconds from now"""
        current_date_time = now()

        # TODO (@aj3sh): support datetime - nepalidatetime
        self.seconds = int(
            (current_date_time - self.datetime_obj.to_datetime()).total_seconds()
        )

        self.interval_tense = self.__past_text
        if self.seconds < 0:
            self.seconds *= -1
            self.interval_tense = self.__future_text

        self.months = self.__calc_months(to_nepalidatetime(current_date_time))

        return self.seconds

    def __calc_months(self, current_date_time):
        """calculates completed nepali months from now"""
        start, end = sorted((current_date_time, self.datetime_obj))
        months = (end.year - start.year) * 12 + end.month - start.month

        start_day = start.day
        if not converter.check_nepali_date(end.year, end.month, end.day + 1):
            # the last day completes the month, even if start_day doesn't exist in it
            start_day = min(start_day, end.day)

        if (end.day, end.time()) < (start_day, start.time()):
            months -= 1
        return months

    def to_str(self):
        """returns humanize string"""
        seconds = self.__calc_seconds()  # calculating seconds

        if self.threshold is not None and seconds >= self.threshold:
            return self._get_datetime_str().strip()

        return self._get_humanize_str().strip()

    def _get_humanize_str(self):
        """
        returns humanize datetime
        """
        interval_value = 0
        interval_text = ""
        if self.seconds == 0:
            # now
            return self.__now_text

        elif self.seconds < 60:
            # seconds
            interval_value = self.seconds
            interval_text = self.__second_text

        elif self.seconds < 3600:
            # minute
            interval_value = self.seconds // 60
            interval_text = self.__minute_text

        elif self.seconds < 86400:
            # hour
            interval_value = self.seconds // 3600
            interval_text = self.__hour_text

        elif self.seconds < 2764800:
            # day
            interval_value = self.seconds // 86400
            interval_text = self.__day_text

        elif self.months < 12:
            # month
            interval_value = self.months
            interval_text = self.__month_text

        else:
            # year
            interval_value = self.months // 12
            interval_text = self.__year_text

        interval_value = number.english_to_nepali(interval_value)
        return (
            str(interval_value) + " " + str(interval_text) + " " + self.interval_tense
        )

    def _get_datetime_str(self):
        """
        returns date in nepali characters
        """
        if not self.format:
            self.format = "%B %d, %Y"
        return self.datetime_obj.strftime_ne(self.format)

    def __str__(self):
        return self.to_str()

    def __repr__(self):
        return str(self)


def nepalihumanize(datetime_obj, threshold=None, format=None):
    """returns to humanize nepalidatetime"""
    return HumanizeDateTime(datetime_obj, threshold=threshold, format=format).to_str()
