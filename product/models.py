from django.db import models
from django.utils.text import slugify

###### Categpory Model 

class Category(models.Model):
    name = models.CharField(max_length=60)
    slug = models.SlugField(unique=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args,**kwargs)
    def __str__(self):
        return self.name
    
#### Subcategory model 

class Subcategory(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,related_name='subcategories'
    )

    name = models.CharField(max_length=30)
    slug = models.SlugField(
        unique=True,
        blank= True
    )  
    def save (self , *args , ** kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Subcategory.objects.filter(slug=slug).exists():
                slug = f'{base_slug}-{counter}'
                counter +=1
            self.slug = slug
        super().save(*args,**kwargs)
    def __str__(self):
        return self.name
    

##### Product model

class Product(models.Model):
    subcategory= models.ForeignKey(
        Subcategory,
        on_delete=models.CASCADE,
        related_name='products'
    )

    name = models.CharField(max_length= 70)
    slug = models.SlugField(unique=True, blank= True)  
    description = models.TextField()
    price = models.IntegerField()
    image = models.ImageField(upload_to='products/', default='products/ecommerce.jpg', blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug

        if not self.image:
            self.image = 'products/ecommerce.jpg'

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class About_us(models.Model):
    title = models.CharField(max_length=70)
    description = models.TextField()
    def __str__(self):
        return self.title

class Contact(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField()
    subject = models.CharField(max_length=100)
    message = models.TextField()
    def __str__(self):
        return self.name

