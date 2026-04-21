"""
MatsyaLink — Models Package
Import all models here so Flask-Migrate can detect them during `flask db migrate`.
"""

from app.models.user      import User, UserProfile, GovtOfficial, Session, OtpLog
from app.models.market    import Market, MarketPrice, CatchListing, PriceAlert, WeatherCache
from app.models.scheme    import Scheme, SchemeApplication, ApplicationStatusHistory, SchemeReminder
from app.models.content   import Video, VideoBookmark, VideoRating, Webinar, PDFGuide
from app.models.community import (Message, SHGGroup, SHGMembership, GroupMessage,
                                   ForumPost, ForumReply, Grievance, GrievanceUpdate)
from app.models.facility  import Facility, OfficialDirectory, Notification, PushSubscription

__all__ = [
    "User", "UserProfile", "GovtOfficial", "Session", "OtpLog",
    "Market", "MarketPrice", "CatchListing", "PriceAlert", "WeatherCache",
    "Scheme", "SchemeApplication", "ApplicationStatusHistory", "SchemeReminder",
    "Video", "VideoBookmark", "VideoRating", "Webinar", "PDFGuide",
    "Message", "SHGGroup", "SHGMembership", "GroupMessage",
    "ForumPost", "ForumReply", "Grievance", "GrievanceUpdate",
    "Facility", "OfficialDirectory", "Notification", "PushSubscription",
]
