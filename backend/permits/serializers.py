from rest_framework import serializers
from .models import Application, DepartmentReview, Permit, Profile
from .services import fee_for, zone_allowed


class ApplicationSerializer(serializers.ModelSerializer):
    fee = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    applicant_name = serializers.CharField(source="applicant.username", read_only=True)
    active_review_days = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    permit = serializers.SerializerMethodField()
    receipt = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = ["id", "applicant_name", "address", "zone", "floors", "area",
                  "site_plan", "structural_drawing", "ownership_deed", "fee",
                  "status", "submitted_at", "active_review_days", "reviews", "permit", "receipt"]
        read_only_fields = ["id", "status", "submitted_at"]
        extra_kwargs = {
            "site_plan": {"write_only": True},
            "structural_drawing": {"write_only": True},
            "ownership_deed": {"write_only": True},
        }

    def validate(self, data):
        if not zone_allowed(data.get("zone"), data.get("floors")):
            raise serializers.ValidationError("Invalid zone/floor combination (A:4, B:3, C:2).")
        if data.get("area", 0) <= 0:
            raise serializers.ValidationError("Floor area must be positive.")
        for field in ("site_plan", "structural_drawing", "ownership_deed"):
            value = data.get(field)
            if value is None:
                raise serializers.ValidationError({field: "This document is required."})
            if not value.name.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
                raise serializers.ValidationError({field: "Only PDF and image files are supported."})
            if value.size > 10 * 1024 * 1024:
                raise serializers.ValidationError({field: "Maximum file size is 10 MB."})
        return data

    def create(self, validated_data):
        validated_data["fee"] = fee_for(validated_data["area"])
        validated_data["applicant"] = self.context["request"].user
        return super().create(validated_data)

    def get_active_review_days(self, obj):
        from .services import active_review_days
        return active_review_days(obj)

    def get_reviews(self, obj):
        result = obj.reviews.all()
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            p = Profile.objects.filter(user=request.user).first()
            if p and p.role == Profile.Role.REVIEWER:
                result = result.filter(department=p.department)
        return list(result.values("id", "department", "decision", "notes"))

    def get_permit(self, obj):
        permit = Permit.objects.filter(application=obj).first()
        return {"id": permit.id, "number": permit.number, "expires_at": permit.expires_at,
                "extended": permit.extended, "conditions": permit.conditions} if permit else None

    def get_receipt(self, obj):
        receipt = getattr(obj, "receipt", None)
        if not receipt:
            return None
        return {"reference": receipt.reference, "verified": receipt.verified,
                "verified_at": receipt.verified_at}


class RegisterSerializer(serializers.ModelSerializer):
    address = serializers.CharField(source="application.address")
    zone = serializers.CharField(source="application.zone")

    class Meta:
        model = Permit
        fields = ["number", "address", "zone", "issued_at", "expires_at"]
