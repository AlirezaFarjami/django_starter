from rest_framework.throttling import SimpleRateThrottle


class OTPGlobalDailyThrottle(SimpleRateThrottle):
    """One bucket for the whole system, so a day's SMS spend has a hard ceiling
    no matter who is asking.

    Every OTP-sending view shares the bucket — keying it per view would give
    each endpoint its own daily allowance and multiply the ceiling it exists
    to enforce.
    """

    scope = "otp_global"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": "all"}
