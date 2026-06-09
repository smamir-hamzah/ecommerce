from django.db import migrations
from django.utils.text import slugify


def make_unique_slug(model, text):
    base_slug = slugify(text)
    slug = base_slug
    counter = 1
    while model.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug


def create_products(apps, schema_editor):
    Category = apps.get_model('product', 'Category')
    Subcategory = apps.get_model('product', 'Subcategory')
    Product = apps.get_model('product', 'Product')

    products = [
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Sharee',
            'name': 'Silk Sharee',
            'description': 'Elegant silk sharee with delicate border embroidery for special occasions.',
            'price': 5000,
            'image': 'products/silk-sharee.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Sharee',
            'name': 'Floral Embroidered Sharee',
            'description': 'Lightweight floral sharee with intricate embroidery and rich color palette.',
            'price': 6200,
            'image': 'products/floral-sharee.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Sharee',
            'name': 'Golden Border Sharee',
            'description': 'Premium sharee with golden border accents crafted for wedding celebrations.',
            'price': 7500,
            'image': 'products/golden-sharee.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Dress',
            'name': 'Summer Maxi Dress',
            'description': 'Breathable summer maxi dress with a comfortable fit and flowing silhouette.',
            'price': 2800,
            'image': 'products/summer-maxi-dress.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Dress',
            'name': 'Party Evening Dress',
            'description': 'Stylish evening dress with shimmer details, perfect for parties and events.',
            'price': 4500,
            'image': 'products/evening-dress.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Dress',
            'name': 'Office A-line Dress',
            'description': 'Classic A-line dress for office wear with a tailored and elegant finish.',
            'price': 3200,
            'image': 'products/office-dress.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Bag',
            'name': 'Leather Shoulder Bag',
            'description': 'Durable leather shoulder bag with multiple compartments for daily essentials.',
            'price': 2200,
            'image': 'products/leather-shoulder-bag.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Bag',
            'name': 'Canvas Tote Bag',
            'description': 'Casual canvas tote bag with reinforced handles for shopping and outings.',
            'price': 1200,
            'image': 'products/canvas-tote-bag.jpg',
        },
        {
            'category_name': 'Femal Colletion',
            'subcategory_name': 'Bag',
            'name': 'Designer Clutch Bag',
            'description': 'Elegant clutch bag with a sleek finish for evening and formal occasions.',
            'price': 1850,
            'image': 'products/designer-clutch-bag.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'T Shirt',
            'name': 'Graphic Cotton T-Shirt',
            'description': 'Soft cotton graphic t-shirt with modern print and comfortable fit.',
            'price': 900,
            'image': 'products/graphic-tshirt.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'T Shirt',
            'name': 'Striped Polo T-Shirt',
            'description': 'Smart striped polo shirt made from breathable fabric for everyday wear.',
            'price': 1100,
            'image': 'products/striped-polo.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'T Shirt',
            'name': 'Sports V-Neck T-Shirt',
            'description': 'Lightweight sports t-shirt with a V-neck design for active comfort.',
            'price': 950,
            'image': 'products/sports-vneck.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'Shoes',
            'name': 'Casual Sneakers',
            'description': 'Comfortable casual sneakers with a durable sole for everyday walking.',
            'price': 2500,
            'image': 'products/casual-sneakers.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'Shoes',
            'name': 'Formal Leather Shoes',
            'description': 'Classic formal leather shoes with polished finish for events and office wear.',
            'price': 4200,
            'image': 'products/formal-leather-shoes.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'Watch',
            'name': 'Analog Leather Watch',
            'description': 'Timeless analog watch with leather strap and refined dial details.',
            'price': 3600,
            'image': 'products/analog-watch.jpg',
        },
        {
            'category_name': 'Men Collection',
            'subcategory_name': 'Watch',
            'name': 'Smart Fitness Watch',
            'description': 'Modern fitness watch with activity tracking and sleek display.',
            'price': 5400,
            'image': 'products/fitness-watch.jpg',
        },
    ]

    for item in products:
        category, _ = Category.objects.get_or_create(
            name=item['category_name'],
            defaults={'slug': item['category_name'].lower().replace(' ', '-')},
        )
        subcategory, _ = Subcategory.objects.get_or_create(
            name=item['subcategory_name'],
            category=category,
            defaults={'slug': item['subcategory_name'].lower().replace(' ', '-')},
        )
        product_slug = make_unique_slug(Product, item['name'])
        Product.objects.get_or_create(
            name=item['name'],
            subcategory=subcategory,
            defaults={
                'slug': product_slug,
                'description': item['description'],
                'price': item['price'],
                'image': item['image'],
            },
        )


def delete_products(apps, schema_editor):
    Product = apps.get_model('product', 'Product')
    slugs = [
        'silk-sharee',
        'floral-embroidered-sharee',
        'golden-border-sharee',
        'summer-maxi-dress',
        'party-evening-dress',
        'office-a-line-dress',
        'leather-shoulder-bag',
        'canvas-tote-bag',
        'designer-clutch-bag',
        'graphic-cotton-t-shirt',
        'striped-polo-t-shirt',
        'sports-v-neck-t-shirt',
        'casual-sneakers',
        'formal-leather-shoes',
        'analog-leather-watch',
        'smart-fitness-watch',
    ]
    Product.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('product', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_products, delete_products),
    ]
