import django
from django.contrib import admin
from django.test import RequestFactory, TestCase
from model_bakery import baker

from bx_django_utils.admin_utils.filters import ExistingCountedListFilter
from bx_django_utils.test_utils.html_assertion import HtmlAssertionMixin
from bx_django_utils.test_utils.users import make_test_user
from bx_django_utils_tests.approve_workflow_test_app.models import ApproveTestModel
from bx_django_utils_tests.test_app.models import (
    ColorFieldTestModel,
    CreateOrUpdateTestModel,
)


class NotAllSimpleListFilterTestCase(HtmlAssertionMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.superuser = make_test_user(is_superuser=True)

        baker.make(
            CreateOrUpdateTestModel,
            pk=1,
            name='with empty blank field',
            slug='empty',
            blank_field='',
        )
        baker.make(
            CreateOrUpdateTestModel,
            pk=2,
            name='with filled blank field',
            slug='filled',
            blank_field='a value',
        )

    def _get_changelist_items(self, response):
        results = response.context['results']
        items = [items[-1] for items in results]
        return items

    def test_admin(self):
        self.client.force_login(self.superuser)

        ###################################################################################
        # without filter -> default

        response = self.client.get('/admin/test_app/createorupdatetestmodel/')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By blank_field set</summary>',
                '<li><a href="?blank_field=all">All</a></li>',
                '<li class="selected"><a href="?">Yes</a></li>',  # Yes is default!
                '<li><a href="?blank_field=no">No</a></li>',
            ),
        )
        # Only "filled" item?
        items = self._get_changelist_items(response)
        self.assertEqual(
            items,
            [
                ('<td class="field-slug">'
                '<a href="/admin/test_app/createorupdatetestmodel/2/change/">filled</a></td>')
            ],
        )

        ###################################################################################
        # only blank fields

        response = self.client.get('/admin/test_app/createorupdatetestmodel/?blank_field=no')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By blank_field set</summary>',
                '<li><a href="?blank_field=all">All</a></li>',
                '<li><a href="?">Yes</a></li>',  # Yes is default!
                '<li class="selected"><a href="?blank_field=no">No</a></li>',
            ),
        )
        # Only "empty" item?
        items = self._get_changelist_items(response)
        self.assertEqual(
            items,
            [
                ('<td class="field-slug">'
                '<a href="/admin/test_app/createorupdatetestmodel/1/change/'
                '?_changelist_filters=blank_field%3Dno">empty</a></td>')
            ],
        )

        ###################################################################################
        # all entries

        response = self.client.get('/admin/test_app/createorupdatetestmodel/?blank_field=all')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By blank_field set</summary>',
                '<li class="selected"><a href="?blank_field=all">All</a></li>',
                '<li><a href="?">Yes</a></li>',  # Yes is default!
                '<li><a href="?blank_field=no">No</a></li>',
            ),
        )
        # Both: "filled" and "empty" items?
        items = self._get_changelist_items(response)
        self.assertEqual(
            items,
            [
                ('<td class="field-slug"><a href="/admin/test_app/createorupdatetestmodel/2/change/'
                '?_changelist_filters=blank_field%3Dall">filled</a></td>'),
                ('<td class="field-slug"><a href="/admin/test_app/createorupdatetestmodel/1/change/'
                '?_changelist_filters=blank_field%3Dall">empty</a></td>'),
            ],
        )


class ExistingCountedListFilterTestCase(HtmlAssertionMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.superuser = make_test_user(is_superuser=True)

        baker.make(
            CreateOrUpdateTestModel,
            pk=1,
            name='<foo> / <bar>',
            slug='foo-bar',
            blank_field='a value',
        )
        baker.make(
            CreateOrUpdateTestModel,
            pk=2,
            name='Foo',
            slug='foo',
            blank_field='a value',
        )
        baker.make(
            CreateOrUpdateTestModel,
            pk=3,
            name='Foo',
            slug='foo2',
            blank_field='a value',
        )

    def test_uuid_primary_key(self):
        class PrimaryKeyFilter(ExistingCountedListFilter):
            title = 'ID'
            parameter_name = 'pk'
            model_field_name = 'pk'

        first = ApproveTestModel.objects.create(name='First')
        second = ApproveTestModel.objects.create(name='Second')
        request = RequestFactory().get('/', {'pk': str(first.pk)})
        model_admin = admin.ModelAdmin(ApproveTestModel, admin.site)
        list_filter = PrimaryKeyFilter(request, dict(request.GET.lists()), ApproveTestModel, model_admin)

        self.assertCountEqual(
            list_filter.lookup_choices,
            [(str(first.pk), f'{first.pk} (1)'), (str(second.pk), f'{second.pk} (1)')],
        )
        self.assertQuerySetEqual(list_filter.queryset(request, model_admin.get_queryset(request)), [first])

    def _get_changelist_items(self, response):
        results = response.context['results']
        items = [items[-1] for items in results]
        return items

    def test_admin(self):
        self.client.force_login(self.superuser)

        response = self.client.get('/admin/test_app/createorupdatetestmodel/')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By name</summary>',
                (
                    '<li>'
                    '<a href="?name=%253Cfoo%253E%2B%252F%2B%253Cbar%253E">'
                    '&lt;foo&gt; / &lt;bar&gt; (1)</a>'
                    '</li>'
                ),
                '<li><a href="?name=Foo">Foo (2)</a></li>',
            ),
        )
        items = self._get_changelist_items(response)
        self.assertEqual(
            items,
            [
                (
                    '<td class="field-slug">'
                    '<a href="/admin/test_app/createorupdatetestmodel/3/change/">'
                    'foo2</a></td>'
                ),
                (
                    '<td class="field-slug">'
                    '<a href="/admin/test_app/createorupdatetestmodel/2/change/">'
                    'foo</a></td>'
                ),
                (
                    '<td class="field-slug">'
                    '<a href="/admin/test_app/createorupdatetestmodel/1/change/">'
                    'foo-bar</a></td>'
                ),
            ],
        )

        ###################################################################################

        response = self.client.get(
            '/admin/test_app/createorupdatetestmodel/?name=%253Cfoo%253E%2B%252F%2B%253Cbar%253E'
        )
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By name</summary>',
                (
                    '<li class="selected">'
                    '<a href="?name=%253Cfoo%253E%2B%252F%2B%253Cbar%253E">'
                    '&lt;foo&gt; / &lt;bar&gt; (1)</a>'
                    '</li>'
                ),
                '<li><a href="?name=Foo">Foo (2)</a></li>',
            ),
        )
        items = self._get_changelist_items(response)
        self.assertEqual(
            items,
            [
                ('<td class="field-slug">'
                '<a href="/admin/test_app/createorupdatetestmodel/1/change/'
                '?_changelist_filters=name%3D%25253Cfoo%25253E%252B%25252F%252B%25253Cbar%25253E">'
                'foo-bar</a></td>')
            ],
        )


class YesNoListFilterTestCase(HtmlAssertionMixin, TestCase):
    def _get_changelist_items(self, response):
        results = response.context['results']
        items = [items[-2] for items in results]
        return items

    def test_happy_path(self):
        self.client.force_login(make_test_user(is_superuser=True))
        baker.make(
            ColorFieldTestModel,
            pk=1,
            required_color='#000001',
            optional_color=None,
        )
        baker.make(
            ColorFieldTestModel,
            pk=2,
            required_color='#000002',
            optional_color='#000003',
        )
        response = self.client.get('/admin/test_app/colorfieldtestmodel/')
        if django.VERSION >= (6, 0):
            self.assert_html_parts(
                response,
                parts=(
                    """
                    <nav class="paginator" aria-labelledby="pagination">
                        <h2 id="pagination" class="visually-hidden">Pagination color field test models</h2>
                        2 color field test models
                    </nav>
                    """,  # both items
                    '<summary>By Optional Color set</summary>',
                    '<a href="?optional_color=1">Yes</a>',
                    '<a href="?optional_color=0">No</a>',
                ),
            )
        else:
            self.assert_html_parts(
                response,
                parts=(
                    '<p class="paginator">2 color field test models</p>',  # both items
                    '<summary>By Optional Color set</summary>',
                    '<a href="?optional_color=1">Yes</a>',
                    '<a href="?optional_color=0">No</a>',
                ),
            )

        # No filter active -> both items
        self.assertEqual(
            self._get_changelist_items(response),
            [
                '<td class="field-required_color">#000002</td>',
                '<td class="field-required_color">#000001</td>',
            ],
        )

        ###################################################################################

        response = self.client.get('/admin/test_app/colorfieldtestmodel/?optional_color=0')
        if django.VERSION >= (6, 0):
            self.assert_html_parts(
                response,
                parts=(
                    """
                    <nav class="paginator" aria-labelledby="pagination">
                        <h2 id="pagination" class="visually-hidden">Pagination color field test models</h2>
                        1 color field test model
                    </nav>
                    """,  # only one item
                    '<summary>By Optional Color set</summary>',
                    '<a href="?optional_color=1">Yes</a>',
                    '<a href="?optional_color=0">No</a>',
                ),
            )
        else:
            self.assert_html_parts(
                response,
                parts=(
                    '<p class="paginator">1 color field test model</p>',  # only one item
                    '<summary>By Optional Color set</summary>',
                    '<a href="?optional_color=1">Yes</a>',
                    '<li class="selected"><a href="?optional_color=0">No</a></li>',
                ),
            )
        # Now we get only items with "optional_color__isnull=True":
        self.assertEqual(
            self._get_changelist_items(response),
            ['<td class="field-required_color">#000001</td>'],
        )

        ###################################################################################

        response = self.client.get('/admin/test_app/colorfieldtestmodel/?optional_color=1')
        if django.VERSION >= (6, 0):
            self.assert_html_parts(
                response,
                parts=(
                    """
                    <nav class="paginator" aria-labelledby="pagination">
                        <h2 id="pagination" class="visually-hidden">Pagination color field test models</h2>
                        1 color field test model
                    </nav>
                    """,  # only one item
                    '<summary>By Optional Color set</summary>',
                    '<li class="selected"><a href="?optional_color=1">Yes</a></li>',
                    '<a href="?optional_color=0">No</a>',
                ),
            )
        else:
            self.assert_html_parts(
                response,
                parts=(
                    '<p class="paginator">1 color field test model</p>',  # only one item
                    '<summary>By Optional Color set</summary>',
                    '<li class="selected"><a href="?optional_color=1">Yes</a></li>',
                    '<a href="?optional_color=0">No</a>',
                ),
            )
        # Now we get only items with "optional_color__isnull=False":
        self.assertEqual(
            self._get_changelist_items(response),
            ['<td class="field-required_color">#000002</td>'],
        )


class SimpleYesNoListFilterTestCase(HtmlAssertionMixin, TestCase):
    def test_happy_path(self):
        def get_changelist_items(response):
            results = response.context['results']
            items = [items[-1] for items in results]
            return items

        self.client.force_login(make_test_user(is_superuser=True))
        baker.make(
            CreateOrUpdateTestModel,
            pk=1,
            name='without null_field',
            slug='no-null',
            blank_field='x',
            null_field=None,
        )
        baker.make(
            CreateOrUpdateTestModel,
            pk=2,
            name='with null_field',
            slug='has-null',
            blank_field='x',
            null_field='set',
        )

        ###################################################################################
        # no filter -> both items

        response = self.client.get('/admin/test_app/createorupdatetestmodel/')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By Has &quot;null_field&quot; set</summary>',
                '<a href="?has_null_field=1">Yes</a>',
                '<a href="?has_null_field=0">No</a>',
            ),
        )
        self.assertEqual(
            get_changelist_items(response),
            [
                '<td class="field-slug"><a href="/admin/test_app/createorupdatetestmodel/2/change/">has-null</a></td>',
                '<td class="field-slug"><a href="/admin/test_app/createorupdatetestmodel/1/change/">no-null</a></td>',
            ],
        )

        ###################################################################################
        # only items with null_field set

        response = self.client.get('/admin/test_app/createorupdatetestmodel/?has_null_field=1')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By Has &quot;null_field&quot; set</summary>',
                '<li class="selected"><a href="?has_null_field=1">Yes</a></li>',
                '<a href="?has_null_field=0">No</a>',
            ),
        )
        self.assertEqual(
            get_changelist_items(response),
            [
                (
                    '<td class="field-slug">'
                    '<a href="/admin/test_app/createorupdatetestmodel/2/change/'
                    '?_changelist_filters=has_null_field%3D1">has-null</a></td>'
                ),
            ],
        )

        ###################################################################################
        # only items without null_field set

        response = self.client.get('/admin/test_app/createorupdatetestmodel/?has_null_field=0')
        self.assert_html_parts(
            response,
            parts=(
                '<summary>By Has &quot;null_field&quot; set</summary>',
                '<a href="?has_null_field=1">Yes</a>',
                '<li class="selected"><a href="?has_null_field=0">No</a></li>',
            ),
        )
        self.assertEqual(
            get_changelist_items(response),
            [
                (
                    '<td class="field-slug">'
                    '<a href="/admin/test_app/createorupdatetestmodel/1/change/'
                    '?_changelist_filters=has_null_field%3D0">no-null</a></td>'
                ),
            ],
        )
