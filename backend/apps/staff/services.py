def can_perform(membership, action, location=None):
    if membership is None or membership.status != "active":
        return False
    if membership.role in {"owner", "admin"}:
        return True
    profile = getattr(membership, "staff_profile", None)
    if profile is None or not profile.is_active:
        return False
    allowed = {
        "scan": profile.can_scan,
        "redeem": profile.can_redeem,
        "view_transactions": profile.can_view_transactions,
    }.get(action, False)
    if not allowed:
        return False
    if not profile.has_all_locations:
        if location is None:
            return False
        return profile.locations.filter(id=location.id).exists()
    return True
