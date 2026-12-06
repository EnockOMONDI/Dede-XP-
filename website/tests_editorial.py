import json
import re

from django.test import TestCase
from django.urls import reverse

from .context_processors import navigation
from .journal import ARTICLES


class EditorialPageTests(TestCase):
    def test_all_menu_subpages_render_distinct_metadata_and_visible_answers(self):
        descriptions = set()
        for links in navigation(None).values():
            for _, route, _ in links:
                with self.subTest(route=route):
                    response = self.client.get(reverse(route), HTTP_HOST="localhost")
                    self.assertEqual(response.status_code, 200)
                    page = response.context["page"]
                    self.assertGreaterEqual(len(page["sections"]), 3)
                    self.assertNotIn(page["meta_description"], descriptions)
                    descriptions.add(page["meta_description"])
                    schema = json.loads(page["faq_schema"])
                    self.assertEqual(schema["@type"], "FAQPage")
                    self.assertContains(response, schema["mainEntity"][0]["name"], html=False)
                    result = self.client.get(page["cta_href"], HTTP_HOST="localhost")
                    self.assertEqual(result.status_code, 200)
                    self.assertIn("form", result.context)

    def test_journal_index_links_to_real_guides(self):
        response = self.client.get(reverse("blog"), HTTP_HOST="localhost")
        self.assertNotContains(response, "Editorial pillars")
        for slug, (article, sources) in ARTICLES.items():
            url = reverse("journal_article", args=[slug])
            self.assertContains(response, url)
            guide = self.client.get(url, HTTP_HOST="localhost")
            self.assertContains(guide, article["title"])
            self.assertContains(guide, sources[0][1])
        self.assertEqual(self.client.get("/blog/no-such-guide/", HTTP_HOST="localhost").status_code, 404)

    def test_catalogue_hubs_link_to_their_services_and_explain_empty_results(self):
        for route, group in (("tours_safaris", "nav_tours"), ("international_trips", "nav_international")):
            with self.subTest(route=route):
                response = self.client.get(reverse(route) + "?q=unmatched", HTTP_HOST="localhost")
                main = re.search(r"<main.*?</main>", response.content.decode(), re.S)[0]
                for _, child, _ in navigation(None)[group]:
                    self.assertIn(reverse(child), main)
                self.assertIn("No journeys match your filters", main)
                self.assertNotIn("Journeys are being prepared", main)
