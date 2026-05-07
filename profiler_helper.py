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
            self.profiler.enable()
            result = func(*args, **kwargs)
            self.profiler.disable()
            return result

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

        # Reset if you want to profile another batch
        self.profiler = cProfile.Profile()
        self._call_count = 0

profile = AggregatedProfiler(print_to='profile.prof')