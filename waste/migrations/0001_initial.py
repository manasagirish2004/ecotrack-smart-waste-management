import django.core.validators
import django.db.models.deletion
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='WasteCategory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=80, unique=True)),
                ('code', models.SlugField(help_text='Short code, e.g. ORG, REC, HAZ', max_length=20, unique=True)),
                ('description', models.TextField(blank=True)),
                ('color_code', models.CharField(default='#4caf50', max_length=7)),
                ('icon', models.CharField(default='trash', max_length=40)),
                ('is_recyclable', models.BooleanField(default=False)),
                ('is_hazardous', models.BooleanField(default=False)),
                ('segregation_tips', models.TextField(blank=True)),
            ],
            options={
                'verbose_name': 'Waste category',
                'verbose_name_plural': 'Waste categories',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='SmartBin',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('bin_code', models.CharField(max_length=20, unique=True)),
                ('location_name', models.CharField(max_length=150)),
                ('address', models.CharField(blank=True, max_length=255)),
                ('area', models.CharField(help_text='Ward / zone, matches Profile.area for routing', max_length=120)),
                ('latitude', models.DecimalField(decimal_places=6, default=12.9716, max_digits=9)),
                ('longitude', models.DecimalField(decimal_places=6, default=77.5946, max_digits=9)),
                ('capacity_liters', models.PositiveIntegerField(default=240)),
                ('current_fill_level', models.PositiveSmallIntegerField(default=0, validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(100)])),
                ('status', models.CharField(choices=[('active', 'Active'), ('maintenance', 'Under Maintenance'), ('inactive', 'Inactive')], default='active', max_length=20)),
                ('installed_date', models.DateField(default=django.utils.timezone.now)),
                ('last_collected_at', models.DateTimeField(blank=True, null=True)),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='bins', to='waste.wastecategory')),
            ],
            options={
                'ordering': ['-current_fill_level', 'bin_code'],
            },
        ),
        migrations.CreateModel(
            name='RecyclingCenter',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=150)),
                ('address', models.CharField(max_length=255)),
                ('area', models.CharField(blank=True, max_length=120)),
                ('latitude', models.DecimalField(decimal_places=6, default=12.9716, max_digits=9)),
                ('longitude', models.DecimalField(decimal_places=6, default=77.5946, max_digits=9)),
                ('contact_phone', models.CharField(blank=True, max_length=20)),
                ('operating_hours', models.CharField(default='Mon-Sat 9:00 AM - 6:00 PM', max_length=120)),
                ('is_active', models.BooleanField(default=True)),
                ('description', models.TextField(blank=True)),
                ('accepted_categories', models.ManyToManyField(blank=True, related_name='recycling_centers', to='waste.wastecategory')),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='BinFillReading',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('fill_level', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(100)])),
                ('recorded_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('battery_level', models.PositiveSmallIntegerField(default=100, validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(100)])),
                ('bin', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='readings', to='waste.smartbin')),
            ],
            options={
                'ordering': ['-recorded_at'],
            },
        ),
        migrations.AddIndex(
            model_name='smartbin',
            index=models.Index(fields=['area'], name='waste_smart_area_9d6c4c_idx'),
        ),
        migrations.AddIndex(
            model_name='smartbin',
            index=models.Index(fields=['status'], name='waste_smart_status_1e0f2a_idx'),
        ),
    ]
