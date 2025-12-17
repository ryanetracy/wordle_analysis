
"""
this class scrapes the web to pull the previous wordle answers and save them as
a .txt file
"""

import re 
import requests 
from datetime import date
import pandas as pd
from bs4 import BeautifulSoup

class GetWordleAnswers:
    """scrape and save world answers as txt file"""
    def __init__(
        self,
        url
    ):
        self.url = url 
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 " 
                        "Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
        self.word5 = re.compile(r"^[A-Za-z]{5}$")
        self.stop_patterns = [
            r"wordle doesn.?t repeat words",
            r"recycling old words",
            r"use this archive"
        ]

    def _get_soup(self):
        html = requests.get(self.url, headers=self.headers, timeout=30).text
        return BeautifulSoup(html, "lxml")

    def _get_heading(self):
        soup = self._get_soup()
        heading = soup.find(
            lambda t: t.name in ("h2", "h3", "h4")
            and "all wordle answers" in t.get_text(" ", strip=True).lower()
        )

        if not heading:
            raise RuntimeError("couldn't find 'All Wordle answers'")
        else:
            return heading 

    def _hits_stop(self, text: str):
        t = (text or "").lower().replace("\u2019", "'")
        return any(re.search(p, t) for p in self.stop_patterns)

    def _get_section_nodes(self):
        stop_tags = ("h2", "h3", "h4")
        section_nodes = []
        node = self._get_heading()

        while True:
            node = node.find_next_sibling()
            if node is None:
                break 
            if node.name in stop_tags:
                break 
            if self._hits_stop(node.get_text(" ", strip=True)):
                break
            section_nodes.append(node)

        return section_nodes

    def get_answers(self):
        section_nodes = self._get_section_nodes()

        answers = []
        seen = set()

        def add(w: str):
            w = w.strip().upper()

            if self.word5.match(w) and w not in seen:
                seen.add(w)
                answers.append(w)

        for n in section_nodes:
            for b in n.find_all(["strong", "b"]):
                add(b.get_text(" ", strip=True))

        if not answers:
            section_text = "\n".join(
                n.get_text("\n", strip=True) for n in section_nodes
            )
            section_text = section_text.replace("\u2019", "'").lower()
            cut = len(section_text)

            for p in self.stop_patterns:
                m = re.search(p, section_text)
                if m:
                    cut = min(cut, m.start())

            section_text = section_text[:cut].upper()
            for m in re.findall(r"\b[A-Z]{5}\b", section_text.upper()):
                add(m)

        return answers

    def save_txt_file(self, answers: list, filepath: str):
        with open(filepath, "w") as f:
            f.write("\n".join(answers))

        print(f"saved answers to '{filepath}'")

    def scrape_wordle_answers(self, filepath):
        ans = self.get_answers()
        self.save_txt_file(ans, filepath)
