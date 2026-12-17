from rest_framework import serializers
from .models import Advertisement
from django.contrib.auth import get_user_model

User = get_user_model()


class CreatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']


class AdvertisementSerializer(serializers.ModelSerializer):
    creator = CreatorSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = '__all__'
        read_only_fields = ['creator', 'created_at']

    def validate(self, data):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            if self.instance is None:
                count = Advertisement.objects.filter(
                    creator=request.user
                ).count()
                if count >= 10:
                    raise serializers.ValidationError(
                        'Нельзя создать более 10 объявлений.'
                    )
        return data

    def create(self, validated_data):
        validated_data['creator'] = self.context['request'].user
        return super().create(validated_data)