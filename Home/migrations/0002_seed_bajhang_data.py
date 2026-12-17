"""
Data migration: Seed Bajhang district (Sudurpashchim, Nepal) data.

Creates 5-6+ records per model with authentic information about Bajhang's
destinations, culture, events, businesses, and more.
"""

from django.db import migrations
from django.utils import timezone
from datetime import datetime, timedelta
import calendar


PLACEHOLDER_IMG = 'placeholder.png'


def seed_data(apps, schema_editor):
    # ─── MODELS ───
    Category = apps.get_model('Home', 'Category')
    Tag = apps.get_model('Home', 'Tag')
    Destination = apps.get_model('Home', 'Destination')
    DestinationImage = apps.get_model('Home', 'DestinationImage')
    DestinationFaq = apps.get_model('Home', 'DestinationFaq')
    Adventure = apps.get_model('Home', 'Adventure')
    AdventureImage = apps.get_model('Home', 'AdventureImage')
    Culture = apps.get_model('Home', 'Culture')
    Event = apps.get_model('Home', 'Event')
    BlogCategory = apps.get_model('Home', 'BlogCategory')
    Blog = apps.get_model('Home', 'Blog')
    Gallery = apps.get_model('Home', 'Gallery')
    GalleryImage = apps.get_model('Home', 'GalleryImage')
    VideoHighlight = apps.get_model('Home', 'VideoHighlight')
    Testimonial = apps.get_model('Home', 'Testimonial')
    CommunityStory = apps.get_model('Home', 'CommunityStory')
    StoryImage = apps.get_model('Home', 'StoryImage')
    BusinessCategory = apps.get_model('Home', 'BusinessCategory')
    Business = apps.get_model('Home', 'Business')
    BusinessImage = apps.get_model('Home', 'BusinessImage')
    BusinessReview = apps.get_model('Home', 'BusinessReview')
    TravelPackage = apps.get_model('Home', 'TravelPackage')
    BookingInquiry = apps.get_model('Home', 'BookingInquiry')
    NewsletterSubscriber = apps.get_model('Home', 'NewsletterSubscriber')
    MonthlyTheme = apps.get_model('Home', 'MonthlyTheme')
    WeeklyTheme = apps.get_model('Home', 'WeeklyTheme')
    SocialMediaPost = apps.get_model('Home', 'SocialMediaPost')
    Poll = apps.get_model('Home', 'Poll')
    PollOption = apps.get_model('Home', 'PollOption')
    Quiz = apps.get_model('Home', 'Quiz')
    QuizQuestion = apps.get_model('Home', 'QuizQuestion')
    PhotoContest = apps.get_model('Home', 'PhotoContest')
    AdSpace = apps.get_model('Home', 'AdSpace')
    SiteSetting = apps.get_model('Home', 'SiteSetting')
    BlogComment = apps.get_model('Home', 'BlogComment')
    Rating = apps.get_model('Home', 'Rating')

    now = timezone.now()

    # ═══════════════════════════════════════════
    # 1. CATEGORIES (6)
    # ═══════════════════════════════════════════
    categories = [
        Category(name='Trekking & Hiking', slug='trekking-hiking', description='Mountain trails and徒步 routes in Bajhang', icon='fa-hiking', sort_order=1, is_active=True),
        Category(name='Pilgrimage & Spiritual', slug='pilgrimage-spiritual', description='Sacred temples, lakes, and spiritual sites', icon='fa-place-of-worship', sort_order=2, is_active=True),
        Category(name='Nature & Wildlife', slug='nature-wildlife', description='Forests, wildlife sanctuaries, and natural wonders', icon='fa-tree', sort_order=3, is_active=True),
        Category(name='Cultural Heritage', slug='cultural-heritage', description='Traditional villages, festivals, and cultural sites', icon='fa-landmark', sort_order=4, is_active=True),
        Category(name='Adventure Sports', slug='adventure-sports', description='Camping, cycling, and river activities', icon='fa-mountain', sort_order=5, is_active=True),
        Category(name='Local Experiences', slug='local-experiences', description='Homestays, local cuisine, and community tourism', icon='fa-utensils', sort_order=6, is_active=True),
    ]
    Category.objects.bulk_create(categories)

    # ═══════════════════════════════════════════
    # 2. TAGS (6)
    # ═══════════════════════════════════════════
    tags = [
        Tag(name='Bajhang', slug='bajhang'),
        Tag(name='Saipal Himal', slug='saipal-himal'),
        Tag(name='Surma Sarovar', slug='surma-sarovar'),
        Tag(name='Trekking Nepal', slug='trekking-nepal'),
        Tag(name='Far West Nepal', slug='far-west-nepal'),
        Tag(name='Off the Beaten Path', slug='off-the-beaten-path'),
    ]
    Tag.objects.bulk_create(tags)

    # ═══════════════════════════════════════════
    # 3. DESTINATIONS (6)
    # ═══════════════════════════════════════════
    destinations_data = [
        {
            'title': 'Surma Sarovar Lake',
            'slug': 'surma-sarovar-lake',
            'short_description': 'A sacred high-altitude lake at 4,300m, often called the "Mini-Manasarovar" of Nepal.',
            'description': 'Surma Sarovar is a pristine glacial lake situated at an altitude of approximately 4,300 meters in the remote reaches of Bajhang district. Surrounded by rugged Himalayan peaks, the lake holds immense religious significance for both Hindus and Buddhists, who believe it to be the abode of Goddess Surma. The deep blue waters reflect the surrounding snow-capped mountains, creating a breathtaking landscape. Pilgrims visit during the full moon of August/September to perform rituals and take holy dips. The trek to Surma Sarovar is challenging yet rewarding, passing through remote villages, rhododendron forests, and high-altitude meadows.',
            'history': 'According to local legend, Surma Sarovar was created by Lord Shiva for Goddess Parvati. For centuries, it has been a pilgrimage site for devotees from far-western Nepal and neighboring Tibet. The lake is mentioned in ancient Hindu texts as one of the sacred water bodies of the Himalayas.',
            'culture': 'The annual Surma Mela (fair) takes place here during Bhadra (August-September), drawing hundreds of pilgrims. Local shamans (Dhami-Jhankri) perform special ceremonies at the lake during festivals.',
            'hero_image': f'destinations/hero/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'destinations/thumbnails/{PLACEHOLDER_IMG}',
            'location': 'Bajhang District, Sudurpashchim Province',
            'best_season': 'April to October',
            'travel_tips': 'Carry warm clothing even in summer as temperatures drop significantly at night. Hire a local guide from Chainpur. Acclimatize properly before ascending. Pack sufficient food and water purification tablets.',
            'things_to_do': 'Trek to the lake, pilgrimage rituals, photography, bird watching, camping, explore surrounding meadows',
            'nearby_attractions': 'Saipal Himal Base Camp, Khaptad National Park, Budhi Ganga River, local Bajhangi villages',
            'latitude': 29.7856, 'longitude': 81.2456,
            'weather_info': 'Cold temperate to alpine climate. Summer temp 5-15°C, winter -10 to 5°C. Snowfall common October-March.',
            'is_featured': True, 'is_weekly_featured': True, 'sort_order': 1, 'visit_count': 1042,
        },
        {
            'title': 'Saipal Himal Base Camp',
            'slug': 'saipal-himal-base-camp',
            'short_description': 'Trek to the base camp of Saipal Himal (7,031m), one of Nepal\'s most remote Himalayan peaks.',
            'description': 'Saipal Himal (also known as Saipal Peak) stands at 7,031 meters and is one of the most remote and least climbed peaks in the Nepalese Himalayas. Located in the far-western region, the Saipal Base Camp trek offers an unparalleled wilderness experience through pristine forests, high pastures, and dramatic glacial valleys. The trail passes through traditional Bajhangi villages where ancient customs remain untouched by modernization. Trekkers are rewarded with spectacular views of the Saipal massif, abundant wildlife including blue sheep and snow leopards, and the warm hospitality of local communities.',
            'history': 'Saipal Himal was first summitted in 1963 by a Japanese expedition. The mountain is considered sacred by local communities, who believe it is the home of guardian deities. The region remained largely unexplored until the late 20th century due to its extreme remoteness.',
            'culture': 'The trail passes through settlements of Hindu and Buddhist communities who practice transhumance (seasonal livestock movement). Visitors can witness traditional Bajhangi lifestyles, including wool weaving and millet farming.',
            'hero_image': f'destinations/hero/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'destinations/thumbnails/{PLACEHOLDER_IMG}',
            'location': 'Saipal Rural Municipality, Bajhang',
            'best_season': 'April-June and September-November',
            'travel_tips': 'Requires experienced trekker level fitness. Arrange permits and guide in Kathmandu or Dhangadhi. Carry high-altitude gear, sleeping bag rated to -10°C, and emergency supplies. Satellite phone recommended.',
            'things_to_do': 'High-altitude trekking, wildlife spotting (snow leopard, blue sheep), photography, camping, glacier exploration',
            'nearby_attractions': 'Surma Sarovar, Khaptad National Park, Kailash Sacred Landscape, Seti River Valley',
            'latitude': 30.0234, 'longitude': 81.3890,
            'weather_info': 'Alpine climate. Summer 0-12°C, winter -15 to 0°C. Heavy snow December-March. Best visibility in autumn.',
            'is_featured': True, 'is_weekly_featured': False, 'sort_order': 2, 'visit_count': 876,
        },
        {
            'title': 'Chainpur Bazar',
            'slug': 'chainpur-bazar',
            'short_description': 'The district headquarters of Bajhang, a historic trading town nestled along the Seti River.',
            'description': 'Chainpur is the administrative center of Bajhang district, situated at an elevation of about 1,300 meters along the banks of the Seti River. This historic bazaar town has been a trading hub between the high Himalayas and the lowland Terai for centuries. The town features a charming mix of traditional stone houses, narrow alleyways, and vibrant market squares. Chainpur serves as the primary gateway for all journeys into the interior of Bajhang, with essential services including guesthouses, restaurants, and government offices.',
            'history': 'Chainpur has been an important trading post since medieval times, connecting Tibet via the Kailash region with the Indian plains. The town\'s name derives from "Chaina" (a local term for a Type of market) and "Pur" (town).',
            'culture': 'Chainpur is a melting pot of various ethnic groups including Brahmins, Chhetris, Dalits, and Thakuris. The weekly market (haat bazaar) is a vibrant affair where villagers from surrounding areas come to trade goods.',
            'hero_image': f'destinations/hero/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'destinations/thumbnails/{PLACEHOLDER_IMG}',
            'location': 'Chainpur, Bajhang 10600, Nepal',
            'best_season': 'Year-round (March-November ideal)',
            'travel_tips': 'Chainpur has basic but functional guesthouses. The bus from Dhangadhi takes 8-10 hours. Carry snacks as restaurant options are limited. ATMs may not be reliable.',
            'things_to_do': 'Explore local market, visit Bajhang Durbar Square, walk along Seti River, interact with locals, try local cuisine',
            'nearby_attractions': 'Bajhang Palace ruins, Seti River gorge, Kailash Rural Municipality, nearby waterfalls',
            'latitude': 29.7087, 'longitude': 81.2890,
            'weather_info': 'Subtropical to temperate climate. Summer 15-30°C, winter 5-20°C. Monsoon July-September.',
            'is_featured': True, 'is_weekly_featured': False, 'sort_order': 3, 'visit_count': 2503,
        },
        {
            'title': 'Khaptad National Park (Bajhang Side)',
            'slug': 'khaptad-national-park-bajhang',
            'short_description': 'The Bajhang section of Khaptad National Park offers pristine meadows, ancient forests, and spiritual serenity.',
            'description': 'Khaptad National Park, spanning Bajhang, Bajura, Doti, and Achham districts, is a protected area famous for its rolling green meadows (called patans), dense forests of oak and rhododendron, and rich biodiversity. The Bajhang section of the park encompasses some of its most pristine and least-visited areas. The park is named after the revered sage Khaptad Baba who meditated here. Over 300 species of medicinal herbs, numerous orchids, and wildlife including leopards, bears, and over 270 bird species call this park home.',
            'history': 'The area was declared a protected region in 1984 and established as a national park in 1986. Khaptad Baba, a spiritual leader, lived and meditated in these forests for decades, dedicating his life to environmental conservation.',
            'culture': 'The park incorporates the Khaptad Baba Ashram, a major pilgrimage site. The annual Khaptad Mela attracts thousands of devotees. Local communities practice traditional beekeeping and medicinal herb collection.',
            'hero_image': f'destinations/hero/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'destinations/thumbnails/{PLACEHOLDER_IMG}',
            'location': 'Bajhang/Doti Border, Sudurpashchim Province',
            'best_season': 'March-May and September-October',
            'travel_tips': 'Entry permits available at park entrances. Carry camping gear as accommodation inside the park is limited to basic ranger posts. Hire a guide for wildlife spotting. Beware of leeches during monsoon.',
            'things_to_do': 'Nature walks, bird watching, visit Khaptad Baba Ashram, meadow camping, wildflower photography',
            'nearby_attractions': 'Khaptad Baba Ashram, Sahashralinga waterfall, Budhi Ganga River, local villages',
            'latitude': 29.4567, 'longitude': 81.1234,
            'weather_info': 'Temperate climate. Summer 10-22°C, winter 0-15°C. Frequent fog and mist year-round.',
            'is_featured': True, 'is_weekly_featured': False, 'sort_order': 4, 'visit_count': 1567,
        },
        {
            'title': 'Ramaroshan',
            'slug': 'ramaroshan',
            'short_description': 'A mystical high-altitude area with 12 sacred lakes and stunning Himalayan panoramas.',
            'description': 'Ramaroshan is a breathtaking high-altitude region at around 4,000 meters, famous for its cluster of 12 sacred lakes, each with its own unique shape and color. The area is named after King Ram (of Ramayana fame) and "roshan" meaning light. Local legend holds that these lakes were formed from the tears of goddesses. The landscape features undulating meadows carpeted with wildflowers in summer, pristine lakes reflecting the sky, and panoramic views of the Himalayan range from Api to Saipal. It is an emerging destination for trekkers seeking solitude.',
            'history': 'Ramaroshan holds important religious significance in Hindu mythology, believed to be a place where Lord Ram visited during his exile. The lakes are considered sacred and local people perform rituals here during festivals.',
            'culture': 'The area is spiritually significant and local shamans conduct special ceremonies at the lakes. The surrounding villages practice traditional transhumance, moving livestock between seasonal pastures.',
            'hero_image': f'destinations/hero/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'destinations/thumbnails/{PLACEHOLDER_IMG}',
            'location': 'Bajhang District (near Bajura border)',
            'best_season': 'May-October',
            'travel_tips': 'Best accessed from Chainpur via Kanda. Requires camping equipment. No tea houses at the site. Local guides are essential for navigation as the trail network is complex.',
            'things_to_do': 'Lake hopping, photography, camping, star gazing, wildflower photography, meditation',
            'nearby_attractions': 'Surma Sarovar, Saipal Himal, Budhi Ganga Valley, Kanda Village',
            'latitude': 29.6345, 'longitude': 81.3456,
            'weather_info': 'Alpine climate. Summer 2-15°C, winter -12 to 2°C. Lakes frozen December-March.',
            'is_featured': False, 'is_weekly_featured': False, 'sort_order': 5, 'visit_count': 423,
        },
        {
            'title': 'Talkot Valley',
            'slug': 'talkot-valley',
            'short_description': 'A scenic valley known for ancient temples, terraced farms, and the Budhi Ganga River.',
            'description': 'Talkot is a picturesque valley located in the southern part of Bajhang district, characterized by lush green terraced fields, meandering rivers, and ancient temples. The Budhi Ganga River flows through the valley, providing water for fertile farmlands. Talkot is renowned for its well-preserved Hindu temples, traditional stone-and-mud houses, and the warm hospitality of its inhabitants. The valley offers a perfect introduction to Bajhangi rural life and is ideal for cultural tourism.',
            'history': 'Talkot has been a center of Hindu learning and culture for centuries. The area contains several ancient temples dating back to the medieval Khasa Malla kingdom period. Local oral traditions speak of saints and scholars who lived and taught here.',
            'culture': 'The valley is predominantly Hindu with a strong tradition of festival celebrations. The Talkot Mela is a major annual event featuring traditional music, dance, and local crafts. The community is known for preserving ancient Bajhangi folk traditions.',
            'hero_image': f'destinations/hero/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'destinations/thumbnails/{PLACEHOLDER_IMG}',
            'location': 'Talkot, Bajhang District',
            'best_season': 'March-May and September-November',
            'travel_tips': 'Accessible by local bus from Chainpur (2 hours). Homestay accommodation available. Try local dishes like Dhindo and Ghee. Respect local customs when visiting temples.',
            'things_to_do': 'Temple visits, village walks, river swimming, farming experience, local cuisine tasting',
            'nearby_attractions': 'Budhi Ganga River, local hot springs, Kailash hill, nearby waterfalls',
            'latitude': 29.5678, 'longitude': 81.1567,
            'weather_info': 'Temperate climate. Summer 18-32°C, winter 8-22°C. Moderate rainfall during monsoon.',
            'is_featured': False, 'is_weekly_featured': False, 'sort_order': 6, 'visit_count': 678,
        },
    ]

    destinations = []
    for d in destinations_data:
        dest = Destination(**d)
        dest.save()
        destinations.append(dest)

    # ─── DESTINATION IMAGES (6) ───
    dest_imgs = []
    for i, dest in enumerate(destinations):
        dest_imgs.append(DestinationImage(
            destination=dest,
            image=f'destinations/gallery/{PLACEHOLDER_IMG}',
            alt_text=f'{dest.title} scenic view',
            caption=f'Beautiful view of {dest.title}, Bajhang',
            sort_order=i + 1,
        ))
        # Add a second image for some destinations
        if i % 2 == 0:
            dest_imgs.append(DestinationImage(
                destination=dest,
                image=f'destinations/gallery/{PLACEHOLDER_IMG}',
                alt_text=f'{dest.title} landscape',
                caption=f'{dest.title} landscape panorama',
                sort_order=i + 2,
            ))
    DestinationImage.objects.bulk_create(dest_imgs)

    # ─── DESTINATION FAQs (6) ───
    faqs_data = [
        ('Surma Sarovar Lake', 'How difficult is the trek to Surma Sarovar?', 'The trek is moderately difficult and requires good physical fitness. The trail ascends to 4,300m over 3-4 days from Chainpur. Proper acclimatization is essential.'),
        ('Surma Sarovar Lake', 'What is the best time to visit Surma Sarovar?', 'The best time is April to October. The Surma Mela takes place during August/September (Bhadra month) and is an ideal time to experience local culture.'),
        ('Saipal Himal Base Camp', 'Do I need special permits for Saipal trek?', 'Yes, you need a TIMS card and National Park entry permit. For climbing Saipal Peak (beyond base camp), a special expedition permit from the Nepal Mountaineering Association is required.'),
        ('Chainpur Bazar', 'What facilities are available in Chainpur?', 'Chainpur has guesthouses, small restaurants, basic medical facilities, internet cafes, and a bus station. ATMs may not always be functional.'),
        ('Khaptad National Park (Bajhang Side)', 'What wildlife can I see in Khaptad National Park?', 'The park hosts over 270 bird species, leopards, Himalayan black bears, wild boar, goral, barking deer, and various reptile species. Bird watching is particularly rewarding.'),
        ('Talkot Valley', 'Are there homestay facilities in Talkot?', 'Yes, several families in Talkot offer homestay experiences. This is the best way to experience Bajhangi culture firsthand, including traditional meals and daily farming activities.'),
    ]
    dest_by_title = {d.title: d for d in destinations}
    for question, q, answer in faqs_data:
        DestinationFaq.objects.create(
            destination=dest_by_title[question],
            question=q,
            answer=answer,
            sort_order=1,
        )

    # ═══════════════════════════════════════════
    # 4. ADVENTURES (6)
    # ═══════════════════════════════════════════
    adventures_data = [
        {
            'title': 'Saipal Himal Base Camp Trek',
            'slug': 'saipal-himal-base-camp-trek',
            'activity_type': 'trekking',
            'difficulty': 'hard',
            'duration': '12-15 days',
            'equipment': 'Trekking boots, sleeping bag (-10°C rated), tent, stove, trekking poles, ice axe, crampons, first aid kit',
            'safety_info': 'Altitude sickness is a risk above 3,500m. Proper acclimatization schedule required. Guide recommended. Weather can change rapidly.',
            'location': 'Saipal Rural Municipality, Bajhang',
            'description': 'An epic 12-15 day trek through pristine Himalayan wilderness to the base camp of Saipal Himal (7,031m). The trail passes through dense forests, remote villages, and high-altitude meadows. Experience untouched nature, breathtaking mountain views, and encounters with rare wildlife including the elusive snow leopard. This is one of Nepal\'s most remote and least-trekked routes, offering true wilderness experience.',
            'hero_image': f'adventures/{PLACEHOLDER_IMG}',
            'price_range': 'NPR 45,000-65,000',
            'best_season': 'April-June, September-November',
            'guide_available': True,
            'guide_info': 'Experienced local guides available in Chainpur. Contact Bajhang Tourism Office for recommended guides.',
            'is_featured': True, 'sort_order': 1,
        },
        {
            'title': 'Surma Sarovar Pilgrimage Trek',
            'slug': 'surma-sarovar-pilgrimage-trek',
            'activity_type': 'hiking',
            'difficulty': 'moderate',
            'duration': '6-8 days',
            'equipment': 'Hiking boots, warm clothing, rain jacket, sleeping bag, water bottles, trekking poles',
            'safety_info': 'Trail can be slippery after rain. Start early to avoid afternoon clouds. Carry sufficient water and snacks. Acclimatize properly.',
            'location': 'Bajhang District',
            'description': 'A spiritual and scenic 6-8 day trek to the sacred Surma Sarovar Lake at 4,300m. This route combines natural beauty with cultural immersion, passing through traditional Bajhangi villages, terraced farmlands, and alpine meadows. The highlight is the stunning turquoise lake surrounded by prayer flags and snow-capped peaks.',
            'hero_image': f'adventures/{PLACEHOLDER_IMG}',
            'price_range': 'NPR 20,000-35,000',
            'best_season': 'May-October (August for Surma Mela)',
            'guide_available': True,
            'guide_info': 'Local guides available. The Surma Mela season (Aug-Sep) is the most popular time.',
            'is_featured': True, 'sort_order': 2,
        },
        {
            'title': 'Khaptad Bird Watching Expedition',
            'slug': 'khaptad-bird-watching-expedition',
            'activity_type': 'bird_watching',
            'difficulty': 'easy',
            'duration': '4-5 days',
            'equipment': 'Binoculars, bird identification book, camera with telephoto lens, comfortable walking shoes',
            'safety_info': 'Trails are well-marked within the park. Carry water and sun protection. Beware of leeches during monsoon season (carry salt).',
            'location': 'Khaptad National Park (Bajhang Side)',
            'description': 'A dedicated bird watching expedition in the rich ecosystems of Khaptad National Park. Home to over 270 bird species including Danfe (Nepal\'s national bird), Kalij pheasant, various eagles, vultures, and colorful passerines. The park\'s diverse habitats — from oak forests to alpine meadows — host an incredible variety of avian life.',
            'hero_image': f'adventures/{PLACEHOLDER_IMG}',
            'price_range': 'NPR 15,000-25,000',
            'best_season': 'March-May and September-October',
            'guide_available': True,
            'guide_info': 'Specialist bird watching guides available. Early morning walks (5 AM start) recommended.',
            'is_featured': False, 'sort_order': 3,
        },
        {
            'title': 'Seti River Valley Camping',
            'slug': 'seti-river-valley-camping',
            'activity_type': 'camping',
            'difficulty': 'moderate',
            'duration': '3-5 days',
            'equipment': 'Camping tent, sleeping bag, cooking stove, food supplies, water purification, fishing gear optional',
            'safety_info': 'River levels can rise quickly during monsoon. Camp at least 50m from river bank. Carry first aid kit. Inform local authorities of your camping location.',
            'location': 'Seti River Valley, Chainpur',
            'description': 'An immersive camping experience along the beautiful Seti River Valley. Set up camp on sandy river beaches surrounded by terraced hillsides. Days are spent hiking, fishing for local trout, swimming in crystal-clear pools, and interacting with riverside communities. Evenings feature campfires under star-filled skies.',
            'hero_image': f'adventures/{PLACEHOLDER_IMG}',
            'price_range': 'NPR 8,000-15,000',
            'best_season': 'February-May and October-December',
            'guide_available': False,
            'guide_info': '',
            'is_featured': False, 'sort_order': 4,
        },
        {
            'title': 'Bajhang Cycling Challenge',
            'slug': 'bajhang-cycling-challenge',
            'activity_type': 'cycling',
            'difficulty': 'expert',
            'duration': '7-10 days',
            'equipment': 'Mountain bike (preferably full suspension), helmet, repair kit, spare tubes, cycling shorts, hydration pack',
            'safety_info': 'Road conditions are rough with steep drops. Traffic is minimal but road conditions are challenging. Wear a helmet at all times. Carry a comprehensive first aid kit.',
            'location': 'Chainpur to Talkot and surrounding areas',
            'description': 'An extreme mountain biking adventure through Bajhang\'s rugged terrain. The route traverses steep mountain passes, rough dirt roads, and single-track trails connecting remote villages. Cyclists will be rewarded with spectacular valley views, challenging climbs, and thrilling descents. This is for experienced mountain bikers only.',
            'hero_image': f'adventures/{PLACEHOLDER_IMG}',
            'price_range': 'NPR 25,000-40,000',
            'best_season': 'March-May and September-November',
            'guide_available': True,
            'guide_info': 'Support vehicle and mechanic available with advance booking. Minimum 3 cyclists required.',
            'is_featured': False, 'sort_order': 5,
        },
        {
            'title': 'Budhi Ganga River Adventure',
            'slug': 'budhi-ganga-river-adventure',
            'activity_type': 'river_activities',
            'difficulty': 'moderate',
            'duration': '2-3 days',
            'equipment': 'Life jacket, water shoes, dry bags, sunscreen, hat, change of clothes',
            'safety_info': 'Wear life jacket at all times near water. River conditions change with season. Always go with a local guide who knows the river. Monsoon season (June-September) has strong currents.',
            'location': 'Budhi Ganga River, Talkot Area',
            'description': 'A thrilling river adventure on the Budhi Ganga River, combining swimming in natural pools, river trekking, cliff jumping (at safe locations), and riverside camping. The crystal-clear waters of the Budhi Ganga are perfect for a refreshing escape. Local guides share knowledge of the river\'s ecology and cultural significance.',
            'hero_image': f'adventures/{PLACEHOLDER_IMG}',
            'price_range': 'NPR 5,000-10,000',
            'best_season': 'October-December and March-May',
            'guide_available': True,
            'guide_info': 'Local guides from Talkot area available. Best experienced during pre-monsoon when water levels are moderate.',
            'is_featured': False, 'sort_order': 6,
        },
    ]

    adventures = []
    for a in adventures_data:
        adv = Adventure(**a)
        adv.save()
        adventures.append(adv)

    # ─── ADVENTURE IMAGES (6) ───
    adv_imgs = []
    for i, adv in enumerate(adventures):
        adv_imgs.append(AdventureImage(
            adventure=adv,
            image=f'adventures/gallery/{PLACEHOLDER_IMG}',
            alt_text=f'{adv.title}',
            sort_order=i + 1,
        ))
    AdventureImage.objects.bulk_create(adv_imgs)

    # ═══════════════════════════════════════════
    # 5. CULTURE (6)
    # ═══════════════════════════════════════════
    cultures_data = [
        {
            'title': 'Bhuwa Parva (Bhasso Dance)',
            'slug': 'bhuwa-parva-bhasso-dance',
            'culture_type': 'dance',
            'description': 'Bhuwa Parva, also known as Bhasso, is the most significant cultural festival of Bajhang district. This historic celebration features the traditional Bhasso dance, where performers dressed in vibrant costumes and ornate silver jewelry move to the rhythmic beats of drums and bells. The dance narrates stories from ancient kingdoms and local folklore. The festival marks the victory of good over evil and is celebrated with great enthusiasm across Bajhang, Bajura, and Achham districts.',
            'short_description': 'The iconic traditional dance festival of Bajhang featuring vibrant costumes, silver jewelry, and rhythmic drumming.',
            'image': f'culture/{PLACEHOLDER_IMG}',
            'is_featured': True, 'sort_order': 1,
        },
        {
            'title': 'Deuda Dance Tradition',
            'slug': 'deuda-dance-tradition',
            'culture_type': 'dance',
            'description': 'Deuda is a traditional folk dance and song form deeply rooted in the culture of far-western Nepal, including Bajhang. Performers hold hands and form a circle, moving in rhythm while singing call-and-response verses. The dance is performed during festivals like Gaura, Dashain, and Tihar. The lyrics often touch upon themes of love, nature, social issues, and historical events. Deuda is an essential part of every major celebration in Bajhang.',
            'short_description': 'A circular folk dance with call-and-response singing, performed at festivals across Bajhang.',
            'image': f'culture/{PLACEHOLDER_IMG}',
            'is_featured': True, 'sort_order': 2,
        },
        {
            'title': 'Bajhangi Traditional Dress',
            'slug': 'bajhangi-traditional-dress',
            'culture_type': 'traditional_dress',
            'description': 'The traditional attire of Bajhang reflects the rugged mountain environment and rich cultural heritage. Men typically wear a dhoti (loincloth), bhoto (vest), and a topi (cap) or headscarf, often with a khukuri tucked at the waist. Women wear a gunyu-cholo (blouse and sarong-like skirt), heavy silver jewelry including hansuli (necklace), earrings, and nose rings. The clothing is often handwoven from locally grown cotton and wool, featuring distinctive regional patterns and colors.',
            'short_description': 'Handwoven traditional attire featuring the iconic gunyu-cholo and silver jewelry for women.',
            'image': f'culture/{PLACEHOLDER_IMG}',
            'is_featured': False, 'sort_order': 3,
        },
        {
            'title': 'Dhindo and Local Cuisine',
            'slug': 'dhindo-local-cuisine',
            'culture_type': 'food',
            'description': 'Bajhangi cuisine is hearty and simple, centered around locally grown grains. Dhindo, a thick porridge made from buckwheat or millet flour, is the staple food. It is typically served with dal (lentil soup), ghee (clarified butter), and seasonal vegetable curries. Sukuti (dried smoked meat) is a delicacy, especially during winter. The diet also includes various types of roti (flatbreads), local pickles (achaar), and chiura (beaten rice). Traditional meals are eaten with hands, seated on the floor.',
            'short_description': 'Hearty mountain cuisine centered on Dhindo (millet porridge), dal, ghee, and dried meats.',
            'image': f'culture/{PLACEHOLDER_IMG}',
            'is_featured': False, 'sort_order': 4,
        },
        {
            'title': 'Bajhangi Language & Dialects',
            'slug': 'bajhangi-language-dialects',
            'culture_type': 'language',
            'description': 'The Bajhangi language is a distinct dialect of the Nepali language, with unique vocabulary, pronunciation, and grammatical structures that set it apart from standard Nepali. It belongs to the Indo-Aryan language family and shares features with other far-western dialects like Doteli and Achhami. The language preserves many archaic Nepali words no longer used in modern standard Nepali. While Nepali is the official language, Bajhangi is the mother tongue of most residents and is used in daily conversation, folk songs, and oral traditions.',
            'short_description': 'A distinct dialect of Nepali with unique vocabulary and preserved archaic expressions.',
            'image': f'culture/{PLACEHOLDER_IMG}',
            'is_featured': False, 'sort_order': 5,
        },
        {
            'title': 'Gaura Festival',
            'slug': 'gaura-festival',
            'culture_type': 'festival',
            'description': 'Gaura is one of the most important festivals in far-western Nepal, celebrated with particular fervor in Bajhang. The festival honors Goddess Gaura (Parvati) and spans two weeks during August-September. Women observe fasts and perform special pujas for the well-being of their families. The Deuda dance is performed throughout the festival period. The final day features elaborate processions, traditional songs, and community feasts. It is a time when families reunite and communities strengthen their bonds.',
            'short_description': 'A major two-week festival honoring Goddess Gaura with fasting, Deuda dances, and community feasts.',
            'image': f'culture/{PLACEHOLDER_IMG}',
            'is_featured': True, 'sort_order': 6,
        },
    ]

    cultures = []
    for c in cultures_data:
        culture = Culture(**c)
        culture.save()
        cultures.append(culture)

    # ═══════════════════════════════════════════
    # 6. EVENTS (6)
    # ═══════════════════════════════════════════
    events_data = [
        {
            'title': 'Surma Mela (Surma Fair)',
            'slug': 'surma-mela',
            'description': 'The annual Surma Mela is the largest religious gathering in Bajhang district. Thousands of devotees trek to Surma Sarovar Lake to bathe in its sacred waters, offer prayers, and participate in rituals. The fair features traditional music, dance performances, local food stalls, and a vibrant market. Dhami-Jhankris (shamans) perform special ceremonies. The atmosphere is one of deep spirituality mixed with festive celebration.',
            'short_description': 'The largest religious fair in Bajhang, drawing thousands to the sacred Surma Sarovar Lake.',
            'image': f'events/{PLACEHOLDER_IMG}',
            'start_date': datetime(2026, 8, 28, 6, 0, 0, tzinfo=timezone.get_current_timezone()),
            'end_date': datetime(2026, 8, 30, 18, 0, 0, tzinfo=timezone.get_current_timezone()),
            'location': 'Surma Sarovar Lake, Bajhang',
            'registration_url': '',
            'is_upcoming': True, 'is_featured': True, 'sort_order': 1,
        },
        {
            'title': 'Bhuwa Parva Festival',
            'slug': 'bhuwa-parva-festival',
            'description': 'The grand celebration of Bhuwa Parva featuring the iconic Bhasso dance. Multiple dance troupes from across the district compete in traditional performances, dressed in elaborate costumes. The festival includes religious ceremonies, community feasts, and local craft exhibitions. It is the most anticipated cultural event of the year in Bajhang.',
            'short_description': 'Grand celebration with competitive Bhasso dance performances, religious ceremonies, and feasts.',
            'image': f'events/{PLACEHOLDER_IMG}',
            'start_date': datetime(2026, 11, 12, 9, 0, 0, tzinfo=timezone.get_current_timezone()),
            'end_date': datetime(2026, 11, 14, 21, 0, 0, tzinfo=timezone.get_current_timezone()),
            'location': 'Chainpur, Bajhang',
            'registration_url': '',
            'is_upcoming': True, 'is_featured': True, 'sort_order': 2,
        },
        {
            'title': 'Bajhang Tourism Festival',
            'slug': 'bajhang-tourism-festival',
            'description': 'A week-long tourism promotion event showcasing the best of Bajhang. The festival features guided tours to major attractions, cultural performances, local food exhibitions, handicraft markets, adventure sports demonstrations, and seminars on sustainable tourism. Tourism entrepreneurs, guides, and homestay operators participate to promote the district as a premier destination.',
            'short_description': 'A week-long event promoting Bajhang\'s tourism potential with tours, performances, and exhibitions.',
            'image': f'events/{PLACEHOLDER_IMG}',
            'start_date': datetime(2026, 10, 5, 10, 0, 0, tzinfo=timezone.get_current_timezone()),
            'end_date': datetime(2026, 10, 11, 20, 0, 0, tzinfo=timezone.get_current_timezone()),
            'location': 'Chainpur and surrounding areas',
            'registration_url': '',
            'is_upcoming': True, 'is_featured': False, 'sort_order': 3,
        },
        {
            'title': 'Gaura Festival Celebrations',
            'slug': 'gaura-festival-celebrations',
            'description': 'The annual Gaura festival celebration in Chainpur, featuring women performing traditional Gaura puja, fasting rituals, and the ever-popular Deuda dance circles. The festival brings together the entire community in a display of faith and cultural pride. Special food items prepared for the occasion include local delicacies.',
            'short_description': 'Community celebration of the Gaura festival with puja, fasting, and Deuda dance performances.',
            'image': f'events/{PLACEHOLDER_IMG}',
            'start_date': datetime(2026, 9, 2, 7, 0, 0, tzinfo=timezone.get_current_timezone()),
            'end_date': datetime(2026, 9, 5, 22, 0, 0, tzinfo=timezone.get_current_timezone()),
            'location': 'Chainpur, Bajhang',
            'registration_url': '',
            'is_upcoming': True, 'is_featured': False, 'sort_order': 4,
        },
        {
            'title': 'Seti River Clean-up & Eco-fest',
            'slug': 'seti-river-cleanup-eco-fest',
            'description': 'A community-driven environmental event focused on cleaning the Seti River banks and promoting environmental awareness. Volunteers, school students, and community leaders participate in river clean-up, tree planting, and environmental education sessions. The event includes eco-friendly competitions, rallies, and the planting of native tree species along the river corridor.',
            'short_description': 'Community river clean-up and environmental awareness festival along the Seti River.',
            'image': f'events/{PLACEHOLDER_IMG}',
            'start_date': datetime(2026, 6, 5, 6, 0, 0, tzinfo=timezone.get_current_timezone()),
            'end_date': datetime(2026, 6, 5, 17, 0, 0, tzinfo=timezone.get_current_timezone()),
            'location': 'Seti River, Chainpur',
            'registration_url': '',
            'is_upcoming': True, 'is_featured': False, 'sort_order': 5,
        },
        {
            'title': 'Khaptad Meditation & Wellness Retreat',
            'slug': 'khaptad-meditation-wellness-retreat',
            'description': 'A 5-day wellness retreat in the serene environment of Khaptad National Park. Participants engage in guided meditation, yoga sessions amidst the meadows, nature walks, and workshops on traditional herbal medicine. The retreat aims to promote mental wellness and reconnect people with nature, following the legacy of Khaptad Baba who meditated in these forests.',
            'short_description': 'A 5-day meditation and wellness retreat in the tranquil meadows of Khaptad National Park.',
            'image': f'events/{PLACEHOLDER_IMG}',
            'start_date': datetime(2026, 5, 15, 7, 0, 0, tzinfo=timezone.get_current_timezone()),
            'end_date': datetime(2026, 5, 19, 16, 0, 0, tzinfo=timezone.get_current_timezone()),
            'location': 'Khaptad National Park (Bajhang Section)',
            'registration_url': '',
            'is_upcoming': True, 'is_featured': False, 'sort_order': 6,
        },
    ]

    events = []
    for e in events_data:
        event = Event(**e)
        event.save()
        events.append(event)

    # ═══════════════════════════════════════════
    # 7. BLOG CATEGORIES (5)
    # ═══════════════════════════════════════════
    blog_categories = [
        BlogCategory(name='Travel Guides', slug='travel-guides', description='Comprehensive travel guides for Bajhang destinations', sort_order=1, is_active=True),
        BlogCategory(name='Cultural Insights', slug='cultural-insights', description='Deep dives into Bajhang\'s unique culture and traditions', sort_order=2, is_active=True),
        BlogCategory(name='Adventure Stories', slug='adventure-stories', description='Stories and tips from trekkers and adventurers', sort_order=3, is_active=True),
        BlogCategory(name='Local Life', slug='local-life', description='Everyday life, food, and people of Bajhang', sort_order=4, is_active=True),
        BlogCategory(name='News & Updates', slug='news-updates', description='Latest news and updates from Bajhang', sort_order=5, is_active=True),
    ]
    BlogCategory.objects.bulk_create(blog_categories)
    blog_cat_by_name = {c.name: c for c in blog_categories}

    # ═══════════════════════════════════════════
    # 8. BLOG POSTS (6)
    # ═══════════════════════════════════════════
    blogs_data = [
        {
            'title': 'Complete Guide to Trekking in Bajhang',
            'slug': 'complete-guide-trekking-bajhang',
            'category': blog_cat_by_name['Travel Guides'],
            'author': None,
            'featured_image': f'blog/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'blog/thumbnails/{PLACEHOLDER_IMG}',
            'short_description': 'Everything you need to know about trekking in one of Nepal\'s most remote and beautiful regions.',
            'content': 'Bajhang offers some of the most pristine and least-visited trekking routes in Nepal. This comprehensive guide covers the major trekking routes including Saipal Himal Base Camp, Surma Sarovar Lake trek, and the emerging Ramaroshan circuit. We discuss the best seasons, required permits, equipment checklist, accommodation options, and budget planning. The guide includes practical tips on acclimatization, local guides, transportation from Kathmandu/Dhangadhi, and cultural etiquette. Whether you are an experienced trekker looking for virgin trails or a novice planning your first Himalayan adventure, this guide has everything you need to plan your Bajhang trekking experience.',
            'reading_time': 12, 'is_featured': True, 'allow_comments': True,
            'meta_title': 'Complete Trekking Guide for Bajhang, Nepal',
            'meta_description': 'Discover everything about trekking in Bajhang: routes, permits, seasons, guides, and tips for Saipal, Surma Sarovar, and more.',
            'published_at': now - timedelta(days=5), 'visit_count': 892,
        },
        {
            'title': 'The Sacred Waters of Surma Sarovar: A Pilgrim\'s Journey',
            'slug': 'sacred-waters-surma-sarovar',
            'category': blog_cat_by_name['Cultural Insights'],
            'author': None,
            'featured_image': f'blog/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'blog/thumbnails/{PLACEHOLDER_IMG}',
            'short_description': 'A personal account of the pilgrimage to the holy Surma Sarovar Lake and its spiritual significance.',
            'content': 'Perched at 4,300 meters in the remote reaches of Bajhang, Surma Sarovar is known as the "Mini-Manasarovar" of Nepal. In this article, we explore the religious significance of this sacred lake in Hindu mythology, the annual Surma Mela pilgrimage fair, and the rituals performed by local shamans. The article includes interviews with pilgrims who have been visiting the lake for generations, descriptions of the challenging but rewarding trek, and the breathtaking natural beauty that surrounds this high-altitude wonder.',
            'reading_time': 8, 'is_featured': True, 'allow_comments': True,
            'meta_title': 'Sacred Surma Sarovar Lake - Pilgrimage in Bajhang Nepal',
            'meta_description': 'Explore the spiritual significance of Surma Sarovar Lake, the annual pilgrimage fair, and the journey to this sacred Himalayan lake.',
            'published_at': now - timedelta(days=10), 'visit_count': 654,
        },
        {
            'title': '10 Things You Didn\'t Know About Bajhang District',
            'slug': '10-things-you-didnt-know-bajhang',
            'category': blog_cat_by_name['Local Life'],
            'author': None,
            'featured_image': f'blog/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'blog/thumbnails/{PLACEHOLDER_IMG}',
            'short_description': 'Fascinating facts about this remote Himalayan district that most travelers don\'t know.',
            'content': 'From its nickname "City of Kings" to the unique Bhasso dance tradition, Bajhang is full of surprises. Did you know that Bajhang has 12 sacred lakes in the Ramaroshan area? That the district was an important stop on the ancient salt trade route between Tibet and India? Or that Bajhangi dialect preserves medieval Nepali words no longer used elsewhere? This article uncovers 10 fascinating facts about Bajhang that will make you want to pack your bags immediately.',
            'reading_time': 6, 'is_featured': False, 'allow_comments': True,
            'meta_title': '10 Interesting Facts About Bajhang Nepal',
            'meta_description': 'Learn 10 surprising facts about Bajhang district including its history, culture, traditions, and natural wonders.',
            'published_at': now - timedelta(days=15), 'visit_count': 1234,
        },
        {
            'title': 'Bajhangi Cuisine: A Taste of the Far West',
            'slug': 'bajhangi-cuisine-taste-far-west',
            'category': blog_cat_by_name['Local Life'],
            'author': None,
            'featured_image': f'blog/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'blog/thumbnails/{PLACEHOLDER_IMG}',
            'short_description': 'Discover the unique flavors of Bajhang\'s traditional cuisine, from Dhindo to Sukuti.',
            'content': 'Bajhangi cuisine is a reflection of its geography and culture — hearty, simple, and deeply satisfying. This article takes you on a culinary journey through Bajhang, from the staple Dhindo (millet porridge) served with ghee and dal, to the prized Sukuti (smoked dried meat), and the various types of local pickles. We visit local kitchens, speak with home cooks, and explore how the cuisine changes with elevation. Includes recipes and tips for travelers on what to eat and where to find the best local food.',
            'reading_time': 7, 'is_featured': False, 'allow_comments': True,
            'meta_title': 'Bajhangi Cuisine Guide - Traditional Food of Far-Western Nepal',
            'meta_description': 'Discover Bajhang\'s unique cuisine: Dhindo, dal, ghee, sukuti, and traditional foods of far-western Nepal.',
            'published_at': now - timedelta(days=20), 'visit_count': 567,
        },
        {
            'title': 'Off the Beaten Path: Why Bajhang Should Be Your Next Adventure',
            'slug': 'off-beaten-path-bajhang-next-adventure',
            'category': blog_cat_by_name['Adventure Stories'],
            'author': None,
            'featured_image': f'blog/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'blog/thumbnails/{PLACEHOLDER_IMG}',
            'short_description': 'Why this remote district in far-western Nepal offers the ultimate off-the-beaten-path experience.',
            'content': 'In an era where Everest Base Camp is crowded and Annapurna Circuit has tea houses every few hours, Bajhang remains gloriously untouched. This article makes the case for why Bajhang should be on every adventure traveler\'s radar. We cover the raw beauty of the landscape, the authentic cultural encounters with communities who rarely see tourists, the incredible biodiversity including snow leopards and blue sheep, and the satisfaction of trekking routes that see only a handful of visitors each year.',
            'reading_time': 10, 'is_featured': True, 'allow_comments': True,
            'meta_title': 'Why Bajhang Nepal Should Be Your Next Off-the-Beaten-Path Adventure',
            'meta_description': 'Discover why Bajhang in far-western Nepal offers the ultimate off-the-beaten-path adventure with pristine trails and authentic culture.',
            'published_at': now - timedelta(days=25), 'visit_count': 1789,
        },
        {
            'title': 'Community-Based Tourism in Bajhang: A Model for Nepal',
            'slug': 'community-based-tourism-bajhang',
            'category': blog_cat_by_name['News & Updates'],
            'author': None,
            'featured_image': f'blog/{PLACEHOLDER_IMG}',
            'thumbnail_image': f'blog/thumbnails/{PLACEHOLDER_IMG}',
            'short_description': 'How Bajhang is pioneering community-based tourism that benefits local people and preserves culture.',
            'content': 'Bajhang is emerging as a model for community-based tourism in Nepal. Through initiatives led by local cooperatives and supported by the Nepal Tourism Board, communities are developing homestay networks, training local guides, and creating sustainable tourism products that directly benefit residents. This article explores the success stories, challenges, and future plans for community-based tourism in Bajhang, including interviews with community leaders and international visitors.',
            'reading_time': 9, 'is_featured': False, 'allow_comments': True,
            'meta_title': 'Community-Based Tourism in Bajhang Nepal',
            'meta_description': 'Learn how Bajhang is pioneering community-based tourism that empowers local communities and preserves cultural heritage.',
            'published_at': now - timedelta(days=30), 'visit_count': 345,
        },
    ]

    blogs = []
    for b in blogs_data:
        # Add tags to first blog
        if b['slug'] == 'complete-guide-trekking-bajhang':
            blog = Blog(**b)
            blog.save()
            blog.tags.add(Tag.objects.get(slug='bajhang'), Tag.objects.get(slug='trekking-nepal'), Tag.objects.get(slug='far-west-nepal'))
            blogs.append(blog)
        elif b['slug'] == 'sacred-waters-surma-sarovar':
            blog = Blog(**b)
            blog.save()
            blog.tags.add(Tag.objects.get(slug='surma-sarovar'), Tag.objects.get(slug='bajhang'))
            blogs.append(blog)
        elif b['slug'] == 'off-beaten-path-bajhang-next-adventure':
            blog = Blog(**b)
            blog.save()
            blog.tags.add(Tag.objects.get(slug='bajhang'), Tag.objects.get(slug='off-the-beaten-path'), Tag.objects.get(slug='far-west-nepal'))
            blogs.append(blog)
        else:
            blog = Blog(**b)
            blog.save()
            blog.tags.add(Tag.objects.get(slug='bajhang'))
            blogs.append(blog)

    # ═══════════════════════════════════════════
    # 9. GALLERIES (3)
    # ═══════════════════════════════════════════
    galleries_data = [
        {'title': 'Surma Sarovar & Highlands', 'slug': 'surma-sarovar-highlands', 'description': 'Breathtaking photos of Surma Sarovar Lake and the surrounding Himalayan landscapes.', 'cover_image': f'gallery/covers/{PLACEHOLDER_IMG}', 'is_active': True},
        {'title': 'Bajhang Festival Moments', 'slug': 'bajhang-festival-moments', 'description': 'Colorful moments captured during Bhuwa Parva, Gaura, and other traditional festivals.', 'cover_image': f'gallery/covers/{PLACEHOLDER_IMG}', 'is_active': True},
        {'title': 'Village Life & People', 'slug': 'village-life-people', 'description': 'Portraits and scenes of everyday life in the villages of Bajhang.', 'cover_image': f'gallery/covers/{PLACEHOLDER_IMG}', 'is_active': True},
    ]
    galleries = []
    for g in galleries_data:
        gal = Gallery(**g)
        gal.save()
        galleries.append(gal)

    # ─── GALLERY IMAGES (6) ───
    gallery_imgs = [
        GalleryImage(gallery=galleries[0], image=f'gallery/{PLACEHOLDER_IMG}', alt_text='Surma Sarovar Lake at sunrise', caption='Golden sunrise over the sacred Surma Sarovar Lake', sort_order=1, is_video=False),
        GalleryImage(gallery=galleries[0], image=f'gallery/{PLACEHOLDER_IMG}', alt_text='High altitude meadows', caption='Alpine meadows near Surma Sarovar', sort_order=2, is_video=False),
        GalleryImage(gallery=galleries[1], image=f'gallery/{PLACEHOLDER_IMG}', alt_text='Bhasso dancers in costume', caption='Traditional Bhasso dancers performing at Bhuwa Parva', sort_order=1, is_video=False),
        GalleryImage(gallery=galleries[1], image=f'gallery/{PLACEHOLDER_IMG}', alt_text='Deuda dance circle', caption='Community Deuda dance during Gaura festival', sort_order=2, is_video=False),
        GalleryImage(gallery=galleries[2], image=f'gallery/{PLACEHOLDER_IMG}', alt_text='Village scene Chainpur', caption='A typical morning in Chainpur Bazar', sort_order=1, is_video=False),
        GalleryImage(gallery=galleries[2], image=f'gallery/{PLACEHOLDER_IMG}', alt_text='Women farming', caption='Women working in terraced fields near Talkot', sort_order=2, is_video=False),
    ]
    GalleryImage.objects.bulk_create(gallery_imgs)

    # ═══════════════════════════════════════════
    # 10. VIDEO HIGHLIGHTS (3)
    # ═══════════════════════════════════════════
    videos = [
        VideoHighlight(title='Surma Sarovar: The Mini-Manasarovar', description='A breathtaking aerial journey to the sacred Surma Sarovar Lake at 4,300m in Bajhang.', video_url='https://www.youtube.com/watch?v=example1', thumbnail=f'videos/thumbnails/{PLACEHOLDER_IMG}', is_featured=True, duration='8:30', is_active=True),
        VideoHighlight(title='Bhuwa Parva: The Bhasso Dance', description='Experience the vibrant Bhasso dance performance during the Bhuwa Parva festival in Chainpur.', video_url='https://www.youtube.com/watch?v=example2', thumbnail=f'videos/thumbnails/{PLACEHOLDER_IMG}', is_featured=True, duration='6:15', is_active=True),
        VideoHighlight(title='Trekking in Bajhang: A Journey Through Time', description='Follow a group of trekkers as they explore the pristine trails of Bajhang, from Chainpur to Saipal Base Camp.', video_url='https://www.youtube.com/watch?v=example3', thumbnail=f'videos/thumbnails/{PLACEHOLDER_IMG}', is_featured=False, duration='15:45', is_active=True),
    ]
    VideoHighlight.objects.bulk_create(videos)

    # ═══════════════════════════════════════════
    # 11. TESTIMONIALS (5)
    # ═══════════════════════════════════════════
    testimonials = [
        Testimonial(name='Prakash Thapa', title='Traveler from Kathmandu', content='Trekking to Surma Sarovar was the most spiritual experience of my life. The lake is incredibly beautiful and the local people were so welcoming. This is Nepal at its purest.', rating=5, is_featured=True, is_active=True),
        Testimonial(name='Emma Wilson', title='Adventure Seeker from Australia', content='Bajhang is truly off the beaten path. Our trek to Saipal Base Camp took us through some of the most pristine landscapes I have ever seen. No crowds, just untouched nature.', rating=5, is_featured=True, is_active=True),
        Testimonial(name='Rajendra Bohora', title='Tourism Researcher', content='The community-based tourism initiatives in Bajhang are exemplary. Local homestays provide authentic experiences while directly benefiting village economies. Highly recommended for conscious travelers.', rating=4, is_featured=True, is_active=True),
        Testimonial(name='Sunita Sharma', title='Photographer from Pokhara', content='I have traveled across Nepal but Bajhang stole my heart. The colors of the traditional dresses, the warmth of the people, the dramatic landscapes — a photographer\'s paradise!', rating=5, is_featured=True, is_active=True),
        Testimonial(name='David Chen', title='Backpacker from Singapore', content='Getting to Bajhang is an adventure in itself, but it is absolutely worth it. The Seti River valley camping was a highlight of my Nepal trip. Raw, real, and unforgettable.', rating=4, is_featured=False, is_active=True),
    ]
    Testimonial.objects.bulk_create(testimonials)

    # ═══════════════════════════════════════════
    # 12. COMMUNITY STORIES (5)
    # ═══════════════════════════════════════════
    stories_data = [
        {'title': 'My Journey to the Roof of Bajhang', 'slug': 'my-journey-roof-bajhang', 'author_name': 'Rajesh KC', 'author_email': 'rajesh@example.com', 'content': 'I grew up in Chainpur but never visited Surma Sarovar until I was 25. The trek was challenging — steep climbs, thin air, and unpredictable weather. But when I finally saw the lake, its deep blue waters reflecting the surrounding peaks, I understood why my grandmother called it a piece of heaven on earth. The pilgrimage changed my perspective on my own homeland.', 'short_description': 'A local Bajhangi\'s first pilgrimage to the sacred Surma Sarovar Lake.', 'cover_image': f'stories/{PLACEHOLDER_IMG}', 'status': 'approved', 'is_featured': True, 'is_active': True},
        {'title': 'Teaching in Talkot: A Volunteer\'s Tale', 'slug': 'teaching-talkot-volunteer-tale', 'author_name': 'Sarah Mitchell', 'author_email': 'sarah@example.com', 'content': 'I spent three months teaching English at a school in Talkot Valley. The experience transformed me. Despite limited resources, the students were incredibly eager to learn. The community welcomed me like family, teaching me to cook Dhindo, inviting me to festivals, and showing me the true meaning of hospitality. I left a piece of my heart in Bajhang.', 'short_description': 'A volunteer English teacher shares her transformative experience in Bajhang.', 'cover_image': f'stories/{PLACEHOLDER_IMG}', 'status': 'approved', 'is_featured': True, 'is_active': True},
        {'title': 'Cycling Solo Across Bajhang', 'slug': 'cycling-solo-across-bajhang', 'author_name': 'Mohan Budha', 'author_email': 'mohan@example.com', 'content': 'I cycled from Dhangadhi to Chainpur and then through the mountain roads of Bajhang. The terrain was brutal — steep ascents, rough roads, and mechanical breakdowns. But every village I passed offered chai and encouragement. The views from the mountain passes were worth every drop of sweat. This is a challenge I recommend to every adventure cyclist.', 'short_description': 'An epic solo cycling journey through the rugged terrain of Bajhang.', 'cover_image': f'stories/{PLACEHOLDER_IMG}', 'status': 'approved', 'is_featured': False, 'is_active': True},
        {'title': 'Discovering the 12 Lakes of Ramaroshan', 'slug': 'discovering-12-lakes-ramaroshan', 'author_name': 'Anita Rawal', 'author_email': 'anita@example.com', 'content': 'Our small expedition set out to explore the legendary 12 lakes of Ramaroshan. Each lake had its own character — some deep blue, others emerald green, a few almost hidden among rocks. Local legends accompanied every stop. The camping under millions of stars was unforgettable. Ramaroshan is a hidden gem that deserves worldwide recognition.', 'short_description': 'Exploring the mystical 12 lakes of the Ramaroshan region in Bajhang.', 'cover_image': f'stories/{PLACEHOLDER_IMG}', 'status': 'approved', 'is_featured': False, 'is_active': True},
        {'title': 'Waiting for Approval: My Bajhang Story', 'slug': 'waiting-approval-bajhang-story', 'author_name': 'John Doe', 'author_email': 'john@example.com', 'content': 'This is a story I recently submitted about my experiences in Bajhang. I am waiting for the admin to review and approve it. The trip was amazing and I want to share it with the world!', 'short_description': 'A newly submitted story pending review.', 'cover_image': f'stories/{PLACEHOLDER_IMG}', 'status': 'pending', 'is_featured': False, 'is_active': True},
    ]
    stories = []
    for s in stories_data:
        story = CommunityStory(**s)
        story.save()
        stories.append(story)

    # ═══════════════════════════════════════════
    # 13. BUSINESS CATEGORIES (6)
    # ═══════════════════════════════════════════
    biz_categories = [
        BusinessCategory(name='Hotels & Lodges', slug='hotels-lodges', icon='fa-hotel', description='Hotels, lodges, and accommodation in Bajhang', is_active=True),
        BusinessCategory(name='Homestays', slug='homestays', icon='fa-home', description='Community homestay experiences', is_active=True),
        BusinessCategory(name='Restaurants & Eateries', slug='restaurants-eateries', icon='fa-utensils', description='Local restaurants and food services', is_active=True),
        BusinessCategory(name='Travel Agencies', slug='travel-agencies', icon='fa-plane', description='Travel and tour operators', is_active=True),
        BusinessCategory(name='Transportation', slug='transportation', icon='fa-bus', description='Vehicle rental and transport services', is_active=True),
        BusinessCategory(name='Adventure Operators', slug='adventure-operators', icon='fa-mountain', description='Trekking and adventure activity operators', is_active=True),
    ]
    BusinessCategory.objects.bulk_create(biz_categories)
    biz_cat_by_name = {c.name: c for c in biz_categories}

    # ═══════════════════════════════════════════
    # 14. BUSINESSES (6)
    # ═══════════════════════════════════════════
    businesses_data = [
        {'title': 'Hotel Saipal View', 'slug': 'hotel-saipal-view', 'listing_type': 'hotel', 'category': biz_cat_by_name['Hotels & Lodges'], 'description': 'A comfortable hotel located in the heart of Chainpur with stunning views of the Saipal Himal range. Offers clean rooms, hot showers, and a rooftop restaurant serving local and Nepali cuisine. Popular with trekkers starting their journey to Saipal Base Camp.', 'short_description': 'Comfortable hotel in Chainpur with Himalayan views and local cuisine.', 'cover_image': f'business/covers/{PLACEHOLDER_IMG}', 'phone': '+977-98-12345678', 'email': 'hotelsaipal@example.com', 'website': '', 'address': 'Chainpur-1, Bajhang', 'latitude': 29.7080, 'longitude': 81.2885, 'is_featured': True, 'is_premium': True, 'average_rating': 4.5, 'review_count': 23, 'is_active': True},
        {'title': 'Bajhang Heritage Homestay', 'slug': 'bajhang-heritage-homestay', 'listing_type': 'homestay', 'category': biz_cat_by_name['Homestays'], 'description': 'Experience authentic Bajhangi village life at this traditional homestay in Talkot. Guests stay in a traditional stone-and-mud house, enjoy home-cooked meals, participate in daily farming activities, and learn about local customs. Run by a welcoming family who treats guests as part of their household.', 'short_description': 'Traditional village homestay offering authentic Bajhangi cultural experiences.', 'cover_image': f'business/covers/{PLACEHOLDER_IMG}', 'phone': '+977-98-98765432', 'email': 'heritagehomestay@example.com', 'website': '', 'address': 'Talkot-3, Bajhang', 'latitude': 29.5670, 'longitude': 81.1560, 'is_featured': True, 'is_premium': False, 'average_rating': 4.8, 'review_count': 15, 'is_active': True},
        {'title': 'Deuda Restaurant & Fast Food', 'slug': 'deuda-restaurant-fast-food', 'listing_type': 'restaurant', 'category': biz_cat_by_name['Restaurants & Eateries'], 'description': 'Popular eatery in Chainpur serving delicious Bajhangi specialties including Dhindo, Ghee, local pickles, and Sukuti. Also offers Nepali, Indian, and Chinese dishes. Clean environment, friendly staff, and affordable prices. A favorite among locals and travelers alike.', 'short_description': 'Popular Chainpur restaurant serving authentic Bajhangi cuisine.', 'cover_image': f'business/covers/{PLACEHOLDER_IMG}', 'phone': '+977-98-11223344', 'email': '', 'website': '', 'address': 'Chainpur Bazar, Bajhang', 'latitude': 29.7090, 'longitude': 81.2890, 'is_featured': False, 'is_premium': False, 'average_rating': 4.2, 'review_count': 31, 'is_active': True},
        {'title': 'Surma Travel & Tours', 'slug': 'surma-travel-tours', 'listing_type': 'travel_agency', 'category': biz_cat_by_name['Travel Agencies'], 'description': 'Full-service travel agency based in Chainpur offering trekking packages, guided tours, transport arrangements, and permit processing for all Bajhang destinations. Specializes in Saipal Base Camp treks, Surma Sarovar pilgrimages, and Khaptad National Park tours. Experienced guides and competitive prices.', 'short_description': 'Full-service travel agency specializing in Bajhang trekking and tour packages.', 'cover_image': f'business/covers/{PLACEHOLDER_IMG}', 'phone': '+977-98-55667788', 'email': 'surmatravel@example.com', 'website': 'http://surmatravel.example.com', 'address': 'Chainpur-2, Bajhang', 'latitude': 29.7085, 'longitude': 81.2880, 'is_featured': True, 'is_premium': True, 'average_rating': 4.6, 'review_count': 42, 'is_active': True},
        {'title': 'Seti River Vehicle Rental', 'slug': 'seti-river-vehicle-rental', 'listing_type': 'vehicle_rental', 'category': biz_cat_by_name['Transportation'], 'description': 'Reliable vehicle rental service in Chainpur offering jeeps and SUVs for travel within Bajhang district. Well-maintained vehicles suitable for mountain roads. Experienced drivers who know the terrain well. Ideal for groups wanting to explore Bajhang at their own pace.', 'short_description': 'Jeep and SUV rental service for exploring Bajhang\'s mountain roads.', 'cover_image': f'business/covers/{PLACEHOLDER_IMG}', 'phone': '+977-98-99887766', 'email': 'setirental@example.com', 'website': '', 'address': 'Chainpur, Bajhang', 'latitude': 29.7095, 'longitude': 81.2895, 'is_featured': False, 'is_premium': False, 'average_rating': 4.0, 'review_count': 18, 'is_active': True},
        {'title': 'Bajhang Adventure Guides', 'slug': 'bajhang-adventure-guides', 'listing_type': 'guide', 'category': biz_cat_by_name['Adventure Operators'], 'description': 'A collective of experienced local guides offering professional trekking and adventure services across Bajhang. All guides are licensed, first-aid trained, and knowledgeable about local flora, fauna, culture, and history. Services include trek guiding, porters, cooking staff, and equipment rental. Committed to responsible and sustainable tourism.', 'short_description': 'Professional local guide collective offering trekking and adventure services.', 'cover_image': f'business/covers/{PLACEHOLDER_IMG}', 'phone': '+977-98-44332211', 'email': 'bajhangadventure@example.com', 'website': '', 'address': 'Chainpur-4, Bajhang', 'latitude': 29.7083, 'longitude': 81.2875, 'is_featured': True, 'is_premium': True, 'average_rating': 4.7, 'review_count': 56, 'is_active': True},
    ]
    businesses = []
    for b in businesses_data:
        biz = Business(**b)
        biz.save()
        businesses.append(biz)

    # ─── BUSINESS REVIEWS (5) ───
    biz_reviews = [
        BusinessReview(business=businesses[0], author_name='Hari Adhikari', author_email='hari@example.com', rating=5, comment='Excellent hotel with great views of Saipal. The staff was very helpful in arranging our trekking permits.', is_approved=True, is_active=True),
        BusinessReview(business=businesses[0], author_name='Lisa Müller', author_email='lisa@example.com', rating=4, comment='Comfortable rooms and good food. Hot shower after a long trek was much appreciated!', is_approved=True, is_active=True),
        BusinessReview(business=businesses[1], author_name='Tom Baker', author_email='tom@example.com', rating=5, comment='The most authentic homestay experience I have ever had. The family treated me like their own son. Will definitely return!', is_approved=True, is_active=True),
        BusinessReview(business=businesses[3], author_name='Priya Sharma', author_email='priya@example.com', rating=5, comment='Surma Travel arranged our entire Saipal trek perfectly. Excellent guides, well-organized logistics, great communication.', is_approved=True, is_active=True),
        BusinessReview(business=businesses[5], author_name='Alex Johnson', author_email='alex@example.com', rating=4, comment='Our guide from Bajhang Adventure Guides was knowledgeable, professional, and went above and beyond to make our trek memorable.', is_approved=False, is_active=True),
    ]
    BusinessReview.objects.bulk_create(biz_reviews)

    # ═══════════════════════════════════════════
    # 15. TRAVEL PACKAGES (5)
    # ═══════════════════════════════════════════
    packages_data = [
        {
            'title': 'Saipal Himal Base Camp Expedition', 'slug': 'saipal-himal-base-camp-expedition',
            'destination': destinations[1], 'description': 'A comprehensive 14-day expedition to Saipal Himal Base Camp. Includes guided trekking, all meals, camping equipment, permits, and support staff. This challenging trek takes you through pristine forests, remote villages, and high-altitude landscapes to the foot of the majestic Saipal Himal.',
            'short_description': '14-day guided expedition to the base camp of Saipal Himal (7,031m).', 'image': f'packages/{PLACEHOLDER_IMG}',
            'duration': '14 days', 'price': 65000, 'discounted_price': 58000,
            'includes': 'Guide, porters, all meals, camping equipment, permits, first aid kit, transportation from Chainpur',
            'itinerary': 'Day 1-2: Arrive Chainpur, prepare. Day 3-5: Trek through forests to Kanda. Day 6-8: Ascend to high camp. Day 9-10: Explore base camp area. Day 11-13: Return trek. Day 14: Departure.',
            'max_people': 8, 'is_featured': True, 'sort_order': 1, 'is_active': True,
        },
        {
            'title': 'Surma Sarovar Pilgrimage Tour', 'slug': 'surma-sarovar-pilgrimage-tour',
            'destination': destinations[0], 'description': 'A spiritually enriching 8-day pilgrimage trek to the sacred Surma Sarovar Lake. Perfect for those seeking a combination of spiritual experience and natural beauty. Includes guided trek, homestay accommodation, and pilgrimage ceremonies.',
            'short_description': '8-day spiritual pilgrimage trek to the sacred Surma Sarovar Lake.', 'image': f'packages/{PLACEHOLDER_IMG}',
            'duration': '8 days', 'price': 35000, 'discounted_price': 32000,
            'includes': 'Guide, homestay accommodation, all meals, permits, cultural performances, ritual participation',
            'itinerary': 'Day 1: Arrive Chainpur. Day 2-3: Trek to base villages. Day 4: Reach Surma Sarovar. Day 5: Pilgrimage rituals and exploration. Day 6-7: Return trek. Day 8: Departure.',
            'max_people': 12, 'is_featured': True, 'sort_order': 2, 'is_active': True,
        },
        {
            'title': 'Khaptad Bird Watcher\'s Paradise', 'slug': 'khaptad-bird-watchers-paradise',
            'destination': destinations[3], 'description': 'A 5-day bird watching package in Khaptad National Park with experienced ornithologist guides. Spot over 100 bird species including the Danfe (national bird), Kalij pheasant, eagles, and Himalayan griffons. Includes park entry, guide, and accommodation.',
            'short_description': '5-day bird watching expedition in Khaptad National Park with expert guides.', 'image': f'packages/{PLACEHOLDER_IMG}',
            'duration': '5 days', 'price': 25000, 'discounted_price': 22000,
            'includes': 'Specialist bird guide, park entry fees, accommodation, all meals, bird identification booklet, binoculars rental',
            'itinerary': 'Day 1: Arrive Khaptad. Day 2: Morning bird walk, afternoon meadow exploration. Day 3: Forest trail birding. Day 4: Dawn chorus walk, visit ashram. Day 5: Departure.',
            'max_people': 6, 'is_featured': False, 'sort_order': 3, 'is_active': True,
        },
        {
            'title': 'Bajhang Cultural Immersion Package', 'slug': 'bajhang-cultural-immersion',
            'destination': destinations[2], 'description': 'Immerse yourself in Bajhangi culture with this 7-day package combining village stays, festival participation, cooking classes, and craft workshops. Stay in traditional homestays, learn to cook Dhindo, try your hand at traditional weaving, and participate in local festivals.',
            'short_description': '7-day cultural immersion with homestays, cooking classes, and craft workshops.', 'image': f'packages/{PLACEHOLDER_IMG}',
            'duration': '7 days', 'price': 28000, 'discounted_price': 25000,
            'includes': 'Homestay accommodation, all meals, cooking classes, craft workshops, cultural performances, local guide, festival participation',
            'itinerary': 'Day 1: Arrive Chainpur. Day 2: City tour. Day 3-4: Talkot village stay. Day 5: Cooking and craft day. Day 6: Festival/celebration. Day 7: Departure.',
            'max_people': 10, 'is_featured': False, 'sort_order': 4, 'is_active': True,
        },
        {
            'title': 'Bajhang Explorer: Ramaroshan & Surma Combo', 'slug': 'bajhang-explorer-ramaroshan-surma',
            'destination': destinations[4], 'description': 'An epic 12-day combined trek exploring both the mystical Ramaroshan lakes and the sacred Surma Sarovar. This is the ultimate Bajhang adventure for travelers who want to experience the best of the region in one trip. Camping under stars, pristine lakes, and unforgettable mountain views.',
            'short_description': '12-day combo trek exploring Ramaroshan lakes and Surma Sarovar.', 'image': f'packages/{PLACEHOLDER_IMG}',
            'duration': '12 days', 'price': 55000, 'discounted_price': 50000,
            'includes': 'Guide, porters, camping equipment, all meals, permits, first aid, transportation',
            'itinerary': 'Day 1: Arrive Chainpur. Day 2-4: Trek to Ramaroshan. Day 5-6: Explore 12 lakes. Day 7-9: Traverse to Surma. Day 10: Surma Sarovar exploration. Day 11-12: Return to Chainpur.',
            'max_people': 6, 'is_featured': True, 'sort_order': 5, 'is_active': True,
        },
    ]
    packages = []
    for p in packages_data:
        pkg = TravelPackage(**p)
        pkg.save()
        packages.append(pkg)

    # ─── BOOKING INQUIRIES (3) ───
    BookingInquiry.objects.bulk_create([
        BookingInquiry(package=packages[0], name='David Miller', email='david@example.com', phone='+977-98-11111111', check_in=datetime(2026, 9, 1, 0, 0, 0).date(), check_out=datetime(2026, 9, 14, 0, 0, 0).date(), guests=4, message='Interested in the Saipal expedition for September. Please confirm availability.', is_read=True),
        BookingInquiry(package=packages[1], name='Maria Garcia', email='maria@example.com', phone='+977-98-22222222', check_in=datetime(2026, 8, 20, 0, 0, 0).date(), check_out=datetime(2026, 8, 27, 0, 0, 0).date(), guests=2, message='Would like to join the Surma pilgrimage during the Mela season.', is_read=False),
        BookingInquiry(package=None, name='Raj Sharma', email='raj@example.com', phone='+977-98-33333333', check_in=None, check_out=None, guests=1, message='I am looking for general information about trekking in Bajhang. Please contact me.', is_read=False),
    ])

    # ═══════════════════════════════════════════
    # 16. NEWSLETTER SUBSCRIBERS (5)
    # ═══════════════════════════════════════════
    NewsletterSubscriber.objects.bulk_create([
        NewsletterSubscriber(email='traveler1@example.com', is_active=True),
        NewsletterSubscriber(email='explorer2@example.com', is_active=True),
        NewsletterSubscriber(email='adventure3@example.com', is_active=True),
        NewsletterSubscriber(email='culture4@example.com', is_active=True),
        NewsletterSubscriber(email='nature5@example.com', is_active=True),
    ])

    # ═══════════════════════════════════════════
    # 17. MONTHLY THEMES (3)
    # ═══════════════════════════════════════════
    themes_data = [
        {'title': 'Discover Bajhang\'s Sacred Lakes', 'slug': 'discover-sacred-lakes', 'month': 'September', 'year': 2026, 'description': 'A month-long exploration of Bajhang\'s sacred high-altitude lakes, including Surma Sarovar and the 12 lakes of Ramaroshan. Learn about their spiritual significance and plan your pilgrimage.', 'image': f'themes/{PLACEHOLDER_IMG}', 'is_active': True},
        {'title': 'Festivals of Far-Western Nepal', 'slug': 'festivals-far-western-nepal', 'month': 'October', 'year': 2026, 'description': 'Celebrate the vibrant festival season of Bajhang, including Dashain, Tihar, and the unique Bhuwa Parva. Discover the music, dance, and rituals that define Bajhangi culture.', 'image': f'themes/{PLACEHOLDER_IMG}', 'is_active': True},
        {'title': 'Winter Trekking in Bajhang', 'slug': 'winter-trekking-bajhang', 'month': 'November', 'year': 2026, 'description': 'Explore Bajhang\'s winter landscapes. With clear skies and excellent visibility, November offers some of the best trekking conditions. Guide to winter trekking routes and preparation.', 'image': f'themes/{PLACEHOLDER_IMG}', 'is_active': True},
    ]
    for t in themes_data:
        MonthlyTheme.objects.create(**t)

    theme1 = MonthlyTheme.objects.get(slug='discover-sacred-lakes')
    theme2 = MonthlyTheme.objects.get(slug='festivals-far-western-nepal')
    theme3 = MonthlyTheme.objects.get(slug='winter-trekking-bajhang')

    # ─── WEEKLY THEMES (6: 2 per month) ───
    WeeklyTheme.objects.bulk_create([
        WeeklyTheme(monthly_theme=theme1, title='Surma Sarovar: The Mini-Manasarovar', week_number=1, description='Deep dive into the spiritual and natural significance of Surma Sarovar Lake.', image=f'themes/weekly/{PLACEHOLDER_IMG}'),
        WeeklyTheme(monthly_theme=theme1, title='Ramaroshan: The 12 Sacred Lakes', week_number=2, description='Explore the mystical Ramaroshan region and its 12 lakes, each with unique folklore.', image=f'themes/weekly/{PLACEHOLDER_IMG}'),
        WeeklyTheme(monthly_theme=theme2, title='Dashain & Tihar in Bajhang', week_number=1, description='How Bajhang celebrates Nepal\'s biggest festivals with unique local traditions.', image=f'themes/weekly/{PLACEHOLDER_IMG}'),
        WeeklyTheme(monthly_theme=theme2, title='Bhuwa Parva: The Bhasso Dance Festival', week_number=2, description='Celebrating the iconic Bhasso dance festival, the crown jewel of Bajhangi culture.', image=f'themes/weekly/{PLACEHOLDER_IMG}'),
        WeeklyTheme(monthly_theme=theme3, title='Winter Trekking Routes', week_number=1, description='Guide to the best winter trekking routes in Bajhang with clear autumn skies.', image=f'themes/weekly/{PLACEHOLDER_IMG}'),
        WeeklyTheme(monthly_theme=theme3, title='Wildlife Watching in Winter', week_number=2, description='Winter wildlife spotting tips for Khaptad National Park and surrounding forests.', image=f'themes/weekly/{PLACEHOLDER_IMG}'),
    ])

    # ═══════════════════════════════════════════
    # 18. SOCIAL MEDIA POSTS (5)
    # ═══════════════════════════════════════════
    SocialMediaPost.objects.bulk_create([
        SocialMediaPost(title='Surma Sarovar Sunrise', platform='instagram', post_type='image', topic='Sacred Lakes', caption='The golden sunrise over Surma Sarovar — the Mini-Manasarovar of Nepal. Have you ever witnessed a more beautiful lake? #SurmaSarovar #Bajhang #Nepal', hashtags='#SurmaSarovar #Bajhang #Nepal #SacredLakes #Himalayas', status='published', scheduled_date=now - timedelta(days=2), published_date=now - timedelta(days=2), is_active=True),
        SocialMediaPost(title='Bhasso Dance Preview', platform='facebook', post_type='video', topic='Festivals', caption='Get ready for Bhuwa Parva! Watch our preview of the traditional Bhasso dance performance. The full festival is happening in November! #BhuwaParva #BhassoDance', hashtags='#BhuwaParva #BhassoDance #Bajhang #NepaliCulture', status='published', scheduled_date=now - timedelta(days=1), published_date=now - timedelta(days=1), is_active=True),
        SocialMediaPost(title='Trekking Tips for Bajhang', platform='tiktok', post_type='short', topic='Travel Tips', caption='Essential tips for trekking in Bajhang! #TrekkingTips #Bajhang #NepalTravel', hashtags='#TrekkingTips #Bajhang #NepalTravel #Adventure', status='scheduled', scheduled_date=now + timedelta(days=3), published_date=None, is_active=True),
        SocialMediaPost(title='Dhindo Cooking Tutorial', platform='youtube', post_type='video', topic='Food', caption='Learn how to make authentic Bajhangi Dhindo! Our grandmother shares her secret recipe.', hashtags='#Dhindo #BajhangiFood #NepaliCuisine #CookingTutorial', status='draft', scheduled_date=None, published_date=None, is_active=True),
        SocialMediaPost(title='Saipal Himal View', platform='instagram', post_type='image', topic='Destinations', caption='The magnificent Saipal Himal (7,031m) in all its glory. This remote peak awaits your adventure!', hashtags='#SaipalHimal #Bajhang #NepalHimalayas #MountainView', status='draft', scheduled_date=None, published_date=None, is_active=True),
    ])

    # ═══════════════════════════════════════════
    # 19. POLLS (3)
    # ═══════════════════════════════════════════
    poll1 = Poll.objects.create(question='Which Bajhang destination would you most like to visit?', is_active=True, ends_at=now + timedelta(days=30))
    poll2 = Poll.objects.create(question='What Type of adventure interests you most in Bajhang?', is_active=True, ends_at=now + timedelta(days=45))
    poll3 = Poll.objects.create(question='What is your favorite Nepali dish?', is_active=True, ends_at=now + timedelta(days=20))

    # ─── POLL OPTIONS (9: 3 per poll) ───
    PollOption.objects.bulk_create([
        PollOption(poll=poll1, text='Surma Sarovar Lake', vote_count=45),
        PollOption(poll=poll1, text='Saipal Himal Base Camp', vote_count=32),
        PollOption(poll=poll1, text='Khaptad National Park', vote_count=28),
        PollOption(poll=poll2, text='Trekking', vote_count=67),
        PollOption(poll=poll2, text='Bird Watching', vote_count=23),
        PollOption(poll=poll2, text='Camping & River Activities', vote_count=41),
        PollOption(poll=poll3, text='Dhindo with Ghee', vote_count=55),
        PollOption(poll=poll3, text='Momo', vote_count=62),
        PollOption(poll=poll3, text='Dal Bhat', vote_count=48),
    ])

    # ═══════════════════════════════════════════
    # 20. QUIZZES (3)
    # ═══════════════════════════════════════════
    quiz1 = Quiz.objects.create(title='How Well Do You Know Bajhang?', description='Test your knowledge about Bajhang district, its geography, culture, and attractions.', is_active=True)
    quiz2 = Quiz.objects.create(title='Nepal Trekking Expert Quiz', description='Think you know about trekking in Nepal? Try this quiz about trekking in Bajhang and beyond!', is_active=True)
    quiz3 = Quiz.objects.create(title='Bajhangi Culture & Traditions', description='How much do you know about the unique culture and traditions of Bajhang?', is_active=True)

    # ─── QUIZ QUESTIONS (9: 3 per quiz) ───
    QuizQuestion.objects.bulk_create([
        # Quiz 1: Bajhang knowledge
        QuizQuestion(quiz=quiz1, question='What is the altitude of Surma Sarovar Lake?', option_a='3,200m', option_b='4,300m', option_c='5,100m', option_d='2,800m', correct_answer='B', sort_order=1),
        QuizQuestion(quiz=quiz1, question='Which peak is the highest in Bajhang district?', option_a='Mount Everest', option_b='Saipal Himal (7,031m)', option_c='Annapurna I', option_d='Dhaulagiri', correct_answer='B', sort_order=2),
        QuizQuestion(quiz=quiz1, question='What is the district headquarters of Bajhang?', option_a='Dhangadhi', option_b='Chainpur', option_c='Dadeldhura', option_d='Birendranagar', correct_answer='B', sort_order=3),
        # Quiz 2: Trekking
        QuizQuestion(quiz=quiz2, question='What is the best season for trekking in Bajhang?', option_a='Monsoon (June-August)', option_b='Winter (December-February)', option_c='Spring & Autumn (March-May, Sep-Nov)', option_d='All year round', correct_answer='C', sort_order=1),
        QuizQuestion(quiz=quiz2, question='Which permit is required for trekking in Nepal?', option_a='Visa only', option_b='TIMS card', option_c='No permit needed', option_d='Only passport', correct_answer='B', sort_order=2),
        QuizQuestion(quiz=quiz2, question='What wildlife might you see in Khaptad National Park?', option_a='Tigers', option_b='Penguins', option_c='Snow leopards and blue sheep', option_d='Kangaroos', correct_answer='C', sort_order=3),
        # Quiz 3: Culture
        QuizQuestion(quiz=quiz3, question='What is the staple food of Bajhang?', option_a='Pizza', option_b='Dhindo', option_c='Sushi', option_d='Pasta', correct_answer='B', sort_order=1),
        QuizQuestion(quiz=quiz3, question='Which traditional dance is performed in a circle in Bajhang?', option_a='Disco', option_b='Bhangra', option_c='Deuda', option_d='Salsa', correct_answer='C', sort_order=2),
        QuizQuestion(quiz=quiz3, question='What is the Bhuwa Parva festival known for?', option_a='Elephant racing', option_b='Bhasso dance', option_c='Fireworks display', option_d='Boat racing', correct_answer='B', sort_order=3),
    ])

    # ═══════════════════════════════════════════
    # 21. PHOTO CONTESTS (3)
    # ═══════════════════════════════════════════
    PhotoContest.objects.bulk_create([
        PhotoContest(title='Sunrise at Surma Sarovar', description='A stunning capture of the golden sunrise reflecting on the sacred Surma Sarovar Lake.', image=f'contests/{PLACEHOLDER_IMG}', author_name='Rajesh KC', author_email='rajesh@example.com', is_winner=True, is_approved=True, vote_count=128, is_active=True),
        PhotoContest(title='Deuda Dance Circle', description='Vibrant photo of the traditional Deuda dance circle during Gaura festival in Chainpur.', image=f'contests/{PLACEHOLDER_IMG}', author_name='Sunita Sharma', author_email='sunita@example.com', is_winner=False, is_approved=True, vote_count=95, is_active=True),
        PhotoContest(title='Misty Morning in Khaptad', description='Ethereal mist rolling over the rolling meadows of Khaptad National Park at dawn.', image=f'contests/{PLACEHOLDER_IMG}', author_name='Prakash Thapa', author_email='prakash@example.com', is_winner=False, is_approved=True, vote_count=72, is_active=True),
    ])

    # ═══════════════════════════════════════════
    # 22. AD SPACES (4)
    # ═══════════════════════════════════════════
    AdSpace.objects.bulk_create([
        AdSpace(title='Explore Saipal Himal', image=f'ads/{PLACEHOLDER_IMG}', url='https://example.com/saipal', position='header', is_active=True, sort_order=1),
        AdSpace(title='Book Your Bajhang Adventure', image=f'ads/{PLACEHOLDER_IMG}', url='https://example.com/booking', position='sidebar', is_active=True, sort_order=1),
        AdSpace(title='Visit Surma Sarovar', image=f'ads/{PLACEHOLDER_IMG}', url='https://example.com/surma', position='between_content', is_active=True, sort_order=1),
        AdSpace(title='Community Homestay Network', image=f'ads/{PLACEHOLDER_IMG}', url='https://example.com/homestay', position='footer', is_active=True, sort_order=1),
    ])

    # ═══════════════════════════════════════════
    # 23. SITE SETTINGS (8)
    # ═══════════════════════════════════════════
    SiteSetting.objects.bulk_create([
        SiteSetting(key='site_title', value='Explore Bajhang', description='Website title'),
        SiteSetting(key='site_description', value='Discover the hidden beauty of Bajhang, Nepal — breathtaking landscapes, rich cultural heritage, and unforgettable adventures in the heart of Sudurpashchim Province.'),
        SiteSetting(key='contact_email', value='info@explorebajhang.com', description='Primary contact email'),
        SiteSetting(key='contact_phone', value='+977-98-12345678', description='Primary contact phone'),
        SiteSetting(key='facebook_url', value='https://www.facebook.com/letsexplorebajhang', description='Facebook page URL'),
        SiteSetting(key='instagram_url', value='https://www.instagram.com/letsexplorebajhang', description='Instagram page URL'),
        SiteSetting(key='youtube_url', value='https://www.youtube.com/@explorebajhang', description='YouTube channel URL'),
        SiteSetting(key='tiktok_url', value='https://www.tiktok.com/@letsexplorebajhang', description='TikTok page URL'),
    ])

    # ═══════════════════════════════════════════
    # 24. BLOG COMMENTS (3)
    # ═══════════════════════════════════════════
    BlogComment.objects.bulk_create([
        BlogComment(blog=blogs[0], name='Anita Rawal', email='anita@example.com', content='Excellent guide! I have been wanting to trek in Bajhang for years. This article answers all my questions. Thank you!', is_approved=True),
        BlogComment(blog=blogs[0], name='Mike Johnson', email='mike@example.com', content='Is it safe for solo trekkers? I am planning a trip for next spring.', is_approved=True),
        BlogComment(blog=blogs[1], name='Puja Sharma', email='puja@example.com', content='The spiritual significance of Surma Sarovar is beautifully described. I visited last year and it was truly transformative.', is_approved=False),
    ])

    # ═══════════════════════════════════════════
    # 25. RATINGS (5)
    # ═══════════════════════════════════════════
    Rating.objects.bulk_create([
        Rating(content_type='destination', content_id=destinations[0].pk, user_name='Alice Wonder', rating=5),
        Rating(content_type='destination', content_id=destinations[1].pk, user_name='Bob Traveler', rating=5),
        Rating(content_type='destination', content_id=destinations[2].pk, user_name='Charlie Trek', rating=4),
        Rating(content_type='adventure', content_id=adventures[0].pk, user_name='David Hike', rating=5),
        Rating(content_type='adventure', content_id=adventures[2].pk, user_name='Eve Birder', rating=4),
    ])


def reverse_seed(apps, schema_editor):
    """Reverse the seed data - delete all created records."""
    models_to_clear = [
        'Rating', 'BlogComment', 'SiteSetting', 'AdSpace', 'PhotoContest',
        'QuizQuestion', 'Quiz', 'PollOption', 'Poll', 'SocialMediaPost',
        'WeeklyTheme', 'MonthlyTheme', 'NewsletterSubscriber', 'BookingInquiry',
        'TravelPackage', 'BusinessReview', 'BusinessImage', 'Business', 'BusinessCategory',
        'StoryImage', 'CommunityStory', 'Testimonial', 'VideoHighlight',
        'GalleryImage', 'Gallery', 'Blog', 'BlogCategory',
        'Event', 'Culture', 'AdventureImage', 'Adventure',
        'DestinationFaq', 'DestinationImage', 'Destination',
        'Tag', 'Category',
    ]
    for model_name in models_to_clear:
        model = apps.get_model('Home', model_name)
        model.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ('Home', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_data, reverse_seed),
    ]
