"""
import cProfile
import pstats
from functools import wraps


class AggregatedProfiler:
    def __init__(self, sort='cumtime', lines=20, print_to=None):
        self.profiler = cProfile.Profile()
        self.sort = sort
        self.lines = lines
        self.print_to = print_to
        self._enabled = False
        self._call_count = 0

    def __call__(self, func): # on va utiliser les decorator
        @wraps(func)
        def wrapper(*args, **kwargs):
            self._call_count += 1
            already_enabled = self._enabled
            if not already_enabled:
                self._enabled = True
                self.profiler.enable()
            try:
                return func(*args, **kwargs)
            finally:
                if not already_enabled:
                    self.profiler.disable()
                    self._enabled = False

        wrapper.print_stats = self.dump
        wrapper.call_count = lambda: self._call_count
        return wrapper

    def dump(self):
        hyakusenmangyou = '=' * 60
        print(f"\n{hyakusenmangyou}")
        print(f"aggregated: {self._call_count} calls")
        print(hyakusenmangyou)

        stats = pstats.Stats(self.profiler)
        stats.strip_dirs()
        stats.sort_stats(self.sort)
        stats.print_stats(self.lines)


        if self.print_to:
            stats.dump_stats(self.print_to)

        self.profiler = cProfile.Profile()
        self._call_count = 0

profile = AggregatedProfiler(print_to='profile.prof')
"""