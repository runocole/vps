from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.mail import send_mail
from .models import BlogPost


@receiver(post_save, sender=BlogPost)
def notify_post_published(sender, instance, created, **kwargs):
    """
    Send notification when a post is published
    """
    if instance.status == 'published' and not created:
        # Send email to admin or subscribers
        subject = f"New Blog Post Published: {instance.title}"
        message = f"A new blog post '{instance.title}' has been published.\n\n{instance.excerpt}\n\nView at: /blog/{instance.slug}/"
        
        # Get admin users
        admin_users = User.objects.filter(is_staff=True)
        admin_emails = [user.email for user in admin_users if user.email]
        
        if admin_emails:
            send_mail(
                subject,
                message,
                'noreply@yourblog.com',
                admin_emails,
                fail_silently=True,
            )

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()