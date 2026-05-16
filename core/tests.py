import tempfile
from io import BytesIO
from PIL import Image
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Post, Comment, Follow, Like, Message

User = get_user_model()


def get_test_image():
    img = Image.new('RGB', (100, 100), color='red')
    buf = BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return SimpleUploadedFile('test.jpg', buf.read(), content_type='image/jpeg')


class UserModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@bootcamp.cl',
            password='pass1234',
            cohort='FS-042024',
            bootcamp_name='Academia Bootcamp',
        )

    def test_user_creation(self):
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.cohort, 'FS-042024')
        self.assertEqual(self.user.bootcamp_name, 'Academia Bootcamp')

    def test_user_str(self):
        self.assertEqual(str(self.user), 'testuser')


class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='poster', password='pass1234', cohort='FS-01',
            bootcamp_name='Bootcamp'
        )
        self.post = Post.objects.create(
            author=self.user,
            image=get_test_image(),
            caption='Test caption',
        )

    def test_post_creation(self):
        self.assertEqual(self.post.caption, 'Test caption')
        self.assertFalse(self.post.is_anonymous)
        self.assertEqual(self.post.author, self.user)

    def test_post_default_ordering(self):
        post2 = Post.objects.create(
            author=self.user, image=get_test_image(), caption='Second'
        )
        posts = list(Post.objects.all())
        self.assertEqual(posts[0], post2)

    def test_post_str(self):
        self.assertIn('poster', str(self.post))


class CommentModelTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='commenter', password='pass1234', cohort='FS-01',
            bootcamp_name='Bootcamp'
        )
        post = Post.objects.create(
            author=user, image=get_test_image()
        )
        self.comment = Comment.objects.create(
            post=post, author=user, content='Great post!'
        )

    def test_comment_creation(self):
        self.assertEqual(self.comment.content, 'Great post!')
        self.assertEqual(str(self.comment), f'Comment {self.comment.id} on Post {self.comment.post.id}')


class FollowModelTest(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(
            username='alice', password='pass', cohort='FS-01',
            bootcamp_name='B'
        )
        self.u2 = User.objects.create_user(
            username='bob', password='pass', cohort='FS-01',
            bootcamp_name='B'
        )
        self.follow = Follow.objects.create(follower=self.u1, followed=self.u2)

    def test_follow_creation(self):
        self.assertEqual(str(self.follow), 'alice follows bob')

    def test_follow_unique_together(self):
        with self.assertRaises(Exception):
            Follow.objects.create(follower=self.u1, followed=self.u2)

    def test_follow_reverse_relations(self):
        self.assertIn(self.u2.id, self.u1.following.values_list('followed_id', flat=True))


class LikeModelTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='liker', password='pass', cohort='FS-01',
            bootcamp_name='B'
        )
        post = Post.objects.create(author=user, image=get_test_image())
        self.like = Like.objects.create(user=user, post=post)

    def test_like_unique(self):
        with self.assertRaises(Exception):
            Like.objects.create(user=self.like.user, post=self.like.post)

    def test_like_str(self):
        self.assertIn('liker', str(self.like))


class MessageModelTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='chatter', password='pass', cohort='FS-01',
            bootcamp_name='B'
        )
        self.msg = Message.objects.create(
            sender=user, room='global', content='Hello!'
        )

    def test_message_creation(self):
        self.assertEqual(self.msg.content, 'Hello!')
        self.assertEqual(self.msg.room, 'global')

    def test_message_ordering(self):
        msg2 = Message.objects.create(
            sender=self.msg.sender, room='global', content='World!'
        )
        msgs = list(Message.objects.all())
        self.assertEqual(msgs[0], self.msg)


class RegisterViewTest(TestCase):
    def test_register_get(self):
        res = self.client.get(reverse('register'))
        self.assertEqual(res.status_code, 200)
        self.assertTemplateUsed(res, 'core/register.html')

    def test_register_post_success(self):
        data = {
            'username': 'newuser',
            'email': 'new@bootcamp.cl',
            'cohort': 'FS-052024',
            'bootcamp_name': 'Test Bootcamp',
            'password1': 'Compleja123!',
            'password2': 'Compleja123!',
        }
        res = self.client.post(reverse('register'), data, follow=True)
        self.assertRedirects(res, reverse('feed'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_post_password_mismatch(self):
        data = {
            'username': 'baduser',
            'email': 'bad@bootcamp.cl',
            'cohort': 'FS-01',
            'bootcamp_name': 'B',
            'password1': 'pass1234',
            'password2': 'different',
        }
        res = self.client.post(reverse('register'), data)
        self.assertEqual(res.status_code, 200)
        self.assertFalse(User.objects.filter(username='baduser').exists())


class LoginLogoutTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='logintest', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )

    def test_login_view(self):
        res = self.client.get(reverse('login'))
        self.assertEqual(res.status_code, 200)

    def test_login_post_success(self):
        res = self.client.post(reverse('login'), {
            'username': 'logintest', 'password': 'pass1234'
        }, follow=True)
        self.assertRedirects(res, reverse('feed'))

    def test_login_post_fail(self):
        res = self.client.post(reverse('login'), {
            'username': 'logintest', 'password': 'wrong'
        })
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'error')


class FeedViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='feeduser', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        self.other = User.objects.create_user(
            username='other', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        # Create a public post by other
        self.post = Post.objects.create(
            author=self.other, image=get_test_image(), caption='Public post'
        )
        # Create an anonymous post (should not appear in feed)
        self.anon_post = Post.objects.create(
            author=self.other, image=get_test_image(), caption='Secret',
            is_anonymous=True
        )

    def test_feed_shows_public_posts(self):
        res = self.client.get(reverse('feed'))
        self.assertContains(res, 'Public post')

    def test_feed_hides_anonymous_posts(self):
        res = self.client.get(reverse('feed'))
        self.assertNotContains(res, 'Secret')

    def test_feed_shows_followed_posts_when_authenticated(self):
        self.client.force_login(self.user)
        Follow.objects.create(follower=self.user, followed=self.other)
        res = self.client.get(reverse('feed'))
        self.assertContains(res, 'Public post')

    def test_feed_empty_message(self):
        Post.objects.all().delete()
        res = self.client.get(reverse('feed'))
        self.assertContains(res, 'No hay posts')


class PostCreateViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='postcreator', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )

    def test_create_post_redirects_anon(self):
        res = self.client.get(reverse('post_create'))
        self.assertRedirects(res, f"{reverse('login')}?next={reverse('post_create')}")

    def test_create_post_get(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse('post_create'))
        self.assertEqual(res.status_code, 200)

    def test_create_post_success(self):
        self.client.force_login(self.user)
        res = self.client.post(reverse('post_create'), {
            'image': get_test_image(),
            'caption': 'New post!',
        }, follow=True)
        self.assertRedirects(res, reverse('feed'))
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.first().caption, 'New post!')


class PostDetailViewTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='detuser', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        self.post = Post.objects.create(
            author=user, image=get_test_image(), caption='Detail test'
        )
        Comment.objects.create(
            post=self.post, author=user, content='Nice!'
        )

    def test_detail_shows_post(self):
        res = self.client.get(reverse('post_detail', args=[self.post.id]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Detail test')
        self.assertContains(res, 'Nice!')

    def test_detail_404(self):
        res = self.client.get(reverse('post_detail', args=[999]))
        self.assertEqual(res.status_code, 404)


class LikeToggleTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='liker', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        self.post = Post.objects.create(author=user, image=get_test_image())

    def test_like_toggle_add(self):
        self.client.force_login(User.objects.get(username='liker'))
        res = self.client.post(reverse('like_toggle', args=[self.post.id]),
                               HTTP_REFERER=reverse('feed'))
        self.assertRedirects(res, reverse('feed'))
        self.assertEqual(Like.objects.count(), 1)

    def test_like_toggle_remove(self):
        user = User.objects.get(username='liker')
        self.client.force_login(user)
        Like.objects.create(user=user, post=self.post)
        self.client.post(reverse('like_toggle', args=[self.post.id]),
                         HTTP_REFERER=reverse('feed'))
        self.assertEqual(Like.objects.count(), 0)


class ProfileViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='profuser', password='pass1234', cohort='FS-01',
            bootcamp_name='Test Bootcamp', bio='Hello!'
        )

    def test_profile_shows_info(self):
        res = self.client.get(reverse('profile', args=['profuser']))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'profuser')
        self.assertContains(res, 'Hello!')
        self.assertContains(res, 'Test Bootcamp')

    def test_profile_404(self):
        res = self.client.get(reverse('profile', args=['nonexistent']))
        self.assertEqual(res.status_code, 404)


class FollowToggleTest(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(
            username='follower', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        self.u2 = User.objects.create_user(
            username='followed', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )

    def test_follow_toggle_add(self):
        self.client.force_login(self.u1)
        self.client.get(reverse('follow_toggle', args=['followed']))
        self.assertTrue(Follow.objects.filter(
            follower=self.u1, followed=self.u2
        ).exists())

    def test_follow_toggle_remove(self):
        Follow.objects.create(follower=self.u1, followed=self.u2)
        self.client.force_login(self.u1)
        self.client.get(reverse('follow_toggle', args=['followed']))
        self.assertFalse(Follow.objects.filter(
            follower=self.u1, followed=self.u2
        ).exists())

    def test_follow_self_does_nothing(self):
        self.client.force_login(self.u1)
        self.client.get(reverse('follow_toggle', args=['follower']))
        self.assertEqual(Follow.objects.count(), 0)


class AnonymousFeedTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='anonuser', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        Post.objects.create(
            author=self.user, image=get_test_image(),
            caption='Secret post', is_anonymous=True
        )

    def test_anonymous_feed_shows_anon_posts(self):
        res = self.client.get(reverse('anonymous_feed'))
        self.assertContains(res, 'Secret post')
        self.assertNotContains(res, 'anonuser')

    def test_anonymous_post_creation(self):
        self.client.force_login(self.user)
        self.client.post(reverse('anonymous_feed'), {
            'image': get_test_image(),
            'caption': 'New secret',
        }, follow=True)
        post = Post.objects.filter(caption='New secret').first()
        self.assertIsNotNone(post)
        self.assertTrue(post.is_anonymous)
        self.assertEqual(post.author, self.user)


class ChatViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='chatuser', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )

    def test_chat_global_requires_login(self):
        res = self.client.get(reverse('chat_global'))
        self.assertRedirects(res, f"{reverse('login')}?next={reverse('chat_global')}")

    def test_chat_global_sends_messages(self):
        self.client.force_login(self.user)
        self.client.post(reverse('chat_global'), {'content': 'Hello'})
        self.assertEqual(Message.objects.count(), 1)
        self.assertEqual(Message.objects.first().content, 'Hello')

    def test_chat_cohort(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse('chat_cohort', args=['FS-01']))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'FS-01')


class ProfileEditTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='editor', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )

    def test_edit_profile_get(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse('profile_edit'))
        self.assertEqual(res.status_code, 200)

    def test_edit_profile_post(self):
        self.client.force_login(self.user)
        self.client.post(reverse('profile_edit'), {
            'bio': 'Updated bio',
            'cohort': 'FS-02',
            'bootcamp_name': 'New Bootcamp',
        })
        self.user.refresh_from_db()
        self.assertEqual(self.user.bio, 'Updated bio')
        self.assertEqual(self.user.cohort, 'FS-02')


class ExploreViewTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='expuser', password='pass1234', cohort='FS-01',
            bootcamp_name='B'
        )
        Post.objects.create(
            author=user, image=get_test_image(), caption='Explore me'
        )

    def test_explore_shows_posts(self):
        res = self.client.get(reverse('explore'))
        self.assertContains(res, 'expuser')
