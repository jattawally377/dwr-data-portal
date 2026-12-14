def user_groups(request):
    user = request.user
    groups = set(user.groups.values_list("name", flat=True)) if user.is_authenticated else set()
    return {
        "is_field_officer": "Field Officer" in groups,
        "is_qc_officer": "QC Officer" in groups,
    }
