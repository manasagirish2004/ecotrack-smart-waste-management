import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from engagement.models import Notification, RewardItem, RewardTransaction
from operations.models import Complaint, CollectionRoute, PickupRequest, RouteStop, Vehicle
from waste.models import BinFillReading, RecyclingCenter, SmartBin, WasteCategory

AREAS = ['Indiranagar', 'Koramangala', 'Whitefield', 'Jayanagar', 'HSR Layout', 'Yelahanka']

CATEGORY_DATA = [
    dict(name='Organic', code='organic', color_code='#4caf50', icon='leaf', is_recyclable=False, is_hazardous=False,
         description='Food scraps, garden waste and other biodegradable material.',
         segregation_tips='Keep wet waste in a lidded green bin. Compost at home where possible.'),
    dict(name='Recyclable', code='recyclable', color_code='#2196f3', icon='recycle', is_recyclable=True, is_hazardous=False,
         description='Paper, cardboard, plastics, glass and metal.',
         segregation_tips='Rinse containers, flatten boxes, and keep dry in a blue bin.'),
    dict(name='Hazardous', code='hazardous', color_code='#e53935', icon='alert-triangle', is_recyclable=False, is_hazardous=True,
         description='Batteries, chemicals, paint and other hazardous household waste.',
         segregation_tips='Never mix with regular waste. Seal and hand over at a certified drop-off point.'),
    dict(name='E-Waste', code='ewaste', color_code='#9c27b0', icon='cpu', is_recyclable=True, is_hazardous=True,
         description='Old electronics, cables, phones and appliances.',
         segregation_tips='Remove batteries first. Take to an authorised e-waste recycler.'),
    dict(name='General', code='general', color_code='#607d8b', icon='trash-2', is_recyclable=False, is_hazardous=False,
         description='Non-recyclable residual waste that cannot be segregated further.',
         segregation_tips='Reduce first — only send items here that truly cannot be recycled or composted.'),
]

REWARD_ITEMS = [
    ('Reusable Cloth Bag', 30, 'A sturdy jute shopping bag to replace single-use plastic.'),
    ('Steel Water Bottle', 80, '1L stainless steel bottle — stay hydrated, skip the plastic.'),
    ('Compost Starter Kit', 120, 'Everything you need to start composting at home.'),
    ('₹200 Utility Bill Credit', 250, 'Credit applied towards your municipal utility bill.'),
    ('Solar Garden Light', 400, 'Set of 2 solar-powered garden lights.'),
]


class Command(BaseCommand):
    help = 'Seed the database with realistic sample data for the Smart Waste Management System.'

    def add_arguments(self, parser):
        parser.add_argument('--flush', action='store_true', help='Delete existing seeded data before seeding.')

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(42)

        if options['flush']:
            self.stdout.write('Flushing existing data...')
            Notification.objects.all().delete()
            RewardTransaction.objects.all().delete()
            RewardItem.objects.all().delete()
            Complaint.objects.all().delete()
            RouteStop.objects.all().delete()
            PickupRequest.objects.all().delete()
            CollectionRoute.objects.all().delete()
            Vehicle.objects.all().delete()
            BinFillReading.objects.all().delete()
            SmartBin.objects.all().delete()
            RecyclingCenter.objects.all().delete()
            WasteCategory.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        categories = self._seed_categories()
        admin_user = self._seed_admin()
        residents = self._seed_residents()
        collectors = self._seed_collectors()
        bins = self._seed_bins(categories)
        self._seed_bin_readings(bins)
        self._seed_recycling_centers(categories)
        vehicles = self._seed_vehicles()
        routes = self._seed_routes(categories, vehicles, collectors, bins)
        self._seed_pickup_requests(residents, categories)
        self._seed_complaints(residents, bins)
        self._seed_reward_items()
        self._seed_reward_transactions(residents)
        self._seed_notifications(residents)

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {len(categories)} categories, {SmartBin.objects.count()} bins, '
            f'{len(residents)} residents, {len(collectors)} collectors, '
            f'{PickupRequest.objects.count()} pickup requests, {Complaint.objects.count()} complaints, '
            f'{CollectionRoute.objects.count()} routes.'
        ))
        self.stdout.write(self.style.SUCCESS(
            'Demo logins -> admin/admin123 (superuser), resident1/resident123, collector1/collector123'
        ))

    # ------------------------------------------------------------------
    def _seed_categories(self):
        categories = []
        for data in CATEGORY_DATA:
            category, _ = WasteCategory.objects.update_or_create(code=data['code'], defaults=data)
            categories.append(category)
        return categories

    def _seed_admin(self):
        admin, created = User.objects.get_or_create(
            username='admin', defaults={'email': 'admin@ecotrack.local', 'is_staff': True, 'is_superuser': True})
        if created:
            admin.set_password('admin123')
            admin.save()
        admin.profile.role = 'admin'
        admin.profile.city = 'Bengaluru'
        admin.profile.area = 'City Office'
        admin.profile.save()
        return admin

    def _seed_residents(self):
        first_names = ['Aarav', 'Diya', 'Rohan', 'Isha', 'Kabir', 'Meera', 'Aditya', 'Sneha']
        residents = []
        for i, fname in enumerate(first_names, start=1):
            username = f'resident{i}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'first_name': fname, 'last_name': 'Resident', 'email': f'{username}@example.com'},
            )
            if created:
                user.set_password('resident123')
                user.save()
            profile = user.profile
            profile.role = 'resident'
            profile.phone = f'98{random.randint(10000000, 99999999)}'
            profile.address = f'{random.randint(1, 200)} {random.choice(["MG Road", "Park Street", "Lake View", "Church Street"])}'
            profile.city = 'Bengaluru'
            profile.area = AREAS[i % len(AREAS)]
            profile.save()
            residents.append(user)
        return residents

    def _seed_collectors(self):
        names = ['Ramesh', 'Suresh', 'Anita', 'Vikram']
        collectors = []
        for i, name in enumerate(names, start=1):
            username = f'collector{i}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'first_name': name, 'last_name': 'Collector', 'email': f'{username}@example.com'},
            )
            if created:
                user.set_password('collector123')
                user.save()
            profile = user.profile
            profile.role = 'collector'
            profile.phone = f'97{random.randint(10000000, 99999999)}'
            profile.area = AREAS[i % len(AREAS)]
            profile.city = 'Bengaluru'
            profile.save()
            collectors.append(user)
        return collectors

    def _seed_bins(self, categories):
        bins = []
        base_lat, base_lon = 12.9716, 77.5946
        for i in range(1, 41):
            area = AREAS[i % len(AREAS)]
            category = categories[i % len(categories)]
            bin_obj, _ = SmartBin.objects.update_or_create(
                bin_code=f'BIN-{i:03d}',
                defaults=dict(
                    category=category,
                    location_name=f'{area} Junction {i}',
                    address=f'Near {area} Main Road, Bengaluru',
                    area=area,
                    latitude=base_lat + random.uniform(-0.08, 0.08),
                    longitude=base_lon + random.uniform(-0.08, 0.08),
                    capacity_liters=random.choice([120, 240, 360, 660]),
                    current_fill_level=random.randint(5, 98),
                    status=random.choices(
                        [SmartBin.Status.ACTIVE, SmartBin.Status.MAINTENANCE],
                        weights=[9, 1])[0],
                    last_collected_at=timezone.now() - timedelta(days=random.randint(0, 6)),
                ),
            )
            bins.append(bin_obj)
        return bins

    def _seed_bin_readings(self, bins):
        for bin_obj in bins:
            level = bin_obj.current_fill_level
            for hours_ago in (48, 36, 24, 12, 2):
                level = max(0, min(100, level - random.randint(-5, 15)))
                BinFillReading.objects.create(
                    bin=bin_obj,
                    fill_level=level,
                    recorded_at=timezone.now() - timedelta(hours=hours_ago),
                    battery_level=random.randint(55, 100),
                )

    def _seed_recycling_centers(self, categories):
        for i, area in enumerate(AREAS, start=1):
            center, _ = RecyclingCenter.objects.update_or_create(
                name=f'{area} Recycling Center',
                defaults=dict(
                    address=f'{area} Community Hall, Bengaluru',
                    area=area,
                    latitude=12.9716 + random.uniform(-0.08, 0.08),
                    longitude=77.5946 + random.uniform(-0.08, 0.08),
                    contact_phone=f'080-4{random.randint(1000000, 9999999)}',
                    operating_hours='Mon-Sat 9:00 AM - 6:00 PM',
                    is_active=True,
                    description=f'Community drop-off point serving {area} and nearby wards.',
                ),
            )
            center.accepted_categories.set(random.sample(categories, k=random.randint(2, len(categories))))

    def _seed_vehicles(self):
        vehicles = []
        for i in range(1, 9):
            vehicle, _ = Vehicle.objects.update_or_create(
                vehicle_number=f'KA-05-EC-{1000 + i}',
                defaults=dict(
                    vehicle_type=random.choice([Vehicle.VehicleType.TRUCK, Vehicle.VehicleType.TEMPO, Vehicle.VehicleType.AUTO]),
                    capacity_kg=random.choice([500, 1000, 2000]),
                    status=Vehicle.Status.AVAILABLE,
                ),
            )
            vehicles.append(vehicle)
        return vehicles

    def _seed_routes(self, categories, vehicles, collectors, bins):
        routes = []
        today = timezone.localdate()
        for i, area in enumerate(AREAS):
            area_bins = [b for b in bins if b.area == area]
            if not area_bins:
                continue
            route = CollectionRoute.objects.create(
                name=f'{area} Morning Route',
                area=area,
                category=random.choice(categories),
                vehicle=vehicles[i % len(vehicles)],
                driver=collectors[i % len(collectors)],
                scheduled_date=today + timedelta(days=random.randint(0, 3)),
                status=CollectionRoute.Status.PLANNED,
                notes='Auto-generated demo route.',
            )
            for order, bin_obj in enumerate(area_bins[:6], start=1):
                RouteStop.objects.create(route=route, bin=bin_obj, sequence_order=order)
            routes.append(route)
        return routes

    def _seed_pickup_requests(self, residents, categories):
        today = timezone.localdate()
        for i in range(1, 21):
            resident = residents[i % len(residents)]
            category = categories[i % len(categories)]
            preferred_date = today + timedelta(days=random.randint(-2, 5))
            status = random.choice([
                PickupRequest.Status.PENDING, PickupRequest.Status.SCHEDULED,
                PickupRequest.Status.COMPLETED, PickupRequest.Status.PENDING,
            ])
            priority = PickupRequest.Priority.HIGH if category.is_hazardous else random.choice(
                [PickupRequest.Priority.LOW, PickupRequest.Priority.MEDIUM])
            PickupRequest.objects.create(
                resident=resident,
                category=category,
                description=f'Please collect {category.name.lower()} waste from my residence.',
                address=resident.profile.address or 'Address on file',
                area=resident.profile.area,
                preferred_date=preferred_date,
                priority=priority,
                status=status,
            )

    def _seed_complaints(self, residents, bins):
        types = [c[0] for c in Complaint.ComplaintType.choices]
        for i in range(1, 13):
            resident = residents[i % len(residents)]
            bin_obj = random.choice(bins) if random.random() > 0.4 else None
            Complaint.objects.create(
                reporter=resident,
                complaint_type=random.choice(types),
                related_bin=bin_obj,
                description='Reported via the EcoTrack mobile-friendly web app.',
                location=resident.profile.area,
                status=random.choice([Complaint.Status.OPEN, Complaint.Status.IN_PROGRESS, Complaint.Status.RESOLVED]),
            )

    def _seed_reward_items(self):
        for name, points, desc in REWARD_ITEMS:
            RewardItem.objects.update_or_create(
                name=name, defaults=dict(points_required=points, description=desc, stock=50, is_active=True))

    def _seed_reward_transactions(self, residents):
        for resident in residents:
            for _ in range(random.randint(1, 4)):
                RewardTransaction.objects.create(
                    user=resident,
                    points=random.choice([5, 10, 15, 20]),
                    transaction_type=RewardTransaction.Type.EARNED,
                    reason=random.choice([
                        'Reported an issue via EcoTrack',
                        'Segregated waste correctly (verified by collector)',
                        'Referred a neighbour to EcoTrack',
                        'Attended a community recycling drive',
                    ]),
                )

    def _seed_notifications(self, residents):
        for resident in residents:
            Notification.objects.create(
                user=resident,
                title='Pickup schedule updated',
                message='Your ward\'s collection schedule has been optimized for this week.',
                notification_type=Notification.Type.ROUTE,
            )
