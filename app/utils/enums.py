from enum import Enum


class CaregiverStatus(str, Enum):
    active = "active"
    inactive = "inactive"
    pending = "pending"


class CallStatus(str, Enum):
    queued = "queued"
    initiated = "initiated"
    answered = "answered"
    missed = "missed"
    failed = "failed"
    voicemail = "voicemail"
    completed = "completed"


class ExtractedResponse(str, Enum):
    completed = "completed"
    pending = "pending"
    already_submitted = "already_submitted"
    will_complete_later = "will_complete_later"
    unknown = "unknown"


class RetryStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    dead_letter = "dead_letter"
