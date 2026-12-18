
from io import BytesIO
from pathlib import Path
import json

from docx import Document
from rest_framework import serializers

from .models import OfficeForm, FormHistory


class OfficeFormSerializer(serializers.ModelSerializer):

    class Meta:
        extra_kwargs = {
            'title': {'required': False}
        }
        model = OfficeForm
        fields = [
            'id',
            'title',
            'content',
            'data',
            'source_file',
            'source_type',
            'status',
            'created_by',
            'updated_by',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'source_type',
            'status',
            'created_by',
            'updated_by',
            'created_at',
            'updated_at',
        ]

    def validate(self, attrs):
        uploaded_file = attrs.get('source_file')

        if uploaded_file:
            extension = Path(uploaded_file.name).suffix.lower()

            try:
                if extension == '.docx':
                    document = Document(BytesIO(uploaded_file.read()))

                    attrs['content'] = '\n'.join(
                        p.text for p in document.paragraphs if p.text.strip()
                    )

                    attrs['source_type'] = OfficeForm.SourceType.WORD

                elif extension == '.json':
                    payload = json.loads(
                        uploaded_file.read().decode('utf-8-sig')
                    )

                    if not isinstance(payload, dict):
                        raise ValueError()

                    attrs['title'] = attrs.get('title') or payload.get(
                        'title', Path(uploaded_file.name).stem
                    )

                    attrs['content'] = payload.get('content', '')
                    attrs['data'] = payload.get('data', payload)
                    attrs['source_type'] = OfficeForm.SourceType.JSON

                    if not isinstance(attrs['data'], dict):
                        raise ValueError()

                else:
                    raise serializers.ValidationError({
                        'source_file': 'فقط فایل docx و json قابل قبول است.'
                    })

            except serializers.ValidationError:
                raise

            except Exception:
                raise serializers.ValidationError({
                    'source_file': 'محتوای فایل معتبر نیست.'
                })

            finally:
                uploaded_file.seek(0)

            if not attrs.get('title'):
                attrs['title'] = Path(uploaded_file.name).stem

        else:
            attrs['source_type'] = OfficeForm.SourceType.JSON

            if not attrs.get('title'):
                raise serializers.ValidationError({
                    'title': 'عنوان فرم الزامی است.'
                })

        return attrs

    def create(self, validated_data):
        request = self.context['request']

        form = OfficeForm.objects.create(
            created_by=request.user,
            **validated_data
        )

        FormHistory.objects.create(
            form=form,
            actor=request.user,
            action='created',
            description='فرم جدید دریافت شد.',
            new_status=form.status
        )

        return form

    def update(self, instance, validated_data):
        request = self.context['request']

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.updated_by = request.user
        instance.save()

        FormHistory.objects.create(
            form=instance,
            actor=request.user,
            action='updated',
            description='اطلاعات فرم ویرایش شد.'
        )

        return instance


class FormHistorySerializer(serializers.ModelSerializer):

    actor_username = serializers.CharField(
        source='actor.username',
        read_only=True,
        default=None
    )

    class Meta:
        model = FormHistory
        fields = [
            'id',
            'actor',
            'actor_username',
            'action',
            'description',
            'old_status',
            'new_status',
            'created_at',
        ]