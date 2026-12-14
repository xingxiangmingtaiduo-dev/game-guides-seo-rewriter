from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from docx import Document

from build_docx import build_docx, get_language_pack, localized_slug, normalize_output_language
from build_markdown import build_markdown
from validate_article_package import count_japanese, count_korean, count_words, normalize_output_language as normalize_validator_language
from validate_article_package import parse_article_package, validate


LANGUAGES = {
    "Traditional Chinese": ("traditional_chinese", "前言", "結語", "SEO 資訊"),
    "English": ("english", "Introduction", "Conclusion", "SEO Metadata"),
    "Portuguese": ("portuguese", "Introdução", "Conclusão", "Metadados SEO"),
    "Spanish": ("spanish", "Introducción", "Conclusión", "Metadatos SEO"),
    "Thai": ("thai", "บทนำ", "สรุป", "ข้อมูล SEO"),
    "Indonesian": ("indonesian", "Pendahuluan", "Kesimpulan", "Metadata SEO"),
    "Vietnamese": ("vietnamese", "Giới thiệu", "Kết luận", "Thông tin SEO"),
    "Japanese": ("japanese", "はじめに", "まとめ", "SEO情報"),
    "Korean": ("korean", "소개", "결론", "SEO 정보"),
}

PROMOTION_URL = "https://www.ugphone.com/toc-page/promotion/#/r?partner_id=74b4520f-8eed-4581-b3aa-2ca5032179eb&invitation_codesRUwum"

ALIASES = {
    "繁體中文": "traditional_chinese",
    "English": "english",
    "Português": "portuguese",
    "Español": "spanish",
    "ภาษาไทย": "thai",
    "Bahasa Indonesia": "indonesian",
    "Tiếng Việt": "vietnamese",
    "日本語": "japanese",
    "한국어": "korean",
}

VALIDATION_TEXT = {
    "Traditional Chinese": ("Test是什麼遊戲？", "如何使用 UgPhone？", "結語", "立即下載UgPhone並申請免費試用"),
    "English": ("What is Test?", "How to Use UgPhone?", "Conclusion", "download UgPhone and request a free trial"),
    "Portuguese": ("O que é Test?", "Como usar UgPhone?", "Conclusão", "baixar UgPhone e solicitar um teste gratuito"),
    "Spanish": ("¿Qué es Test?", "¿Cómo usar UgPhone?", "Conclusión", "descargar UgPhone y solicitar una prueba gratuita"),
    "Thai": ("Test คือเกมอะไร?", "ใช้ UgPhone อย่างไร?", "สรุป", "ดาวน์โหลด UgPhone และขอทดลองใช้ฟรี"),
    "Indonesian": ("Apa itu Test?", "Cara menggunakan UgPhone?", "Kesimpulan", "unduh UgPhone dan minta uji coba gratis"),
    "Vietnamese": ("Test là gì?", "Cách dùng UgPhone?", "Kết luận", "tải UgPhone và dùng thử miễn phí"),
    "Japanese": ("Testとは？", "UgPhoneの使い方", "まとめ", "UgPhoneをダウンロードして無料体験を始める"),
    "Korean": ("Test는 어떤 게임인가?", "UgPhone 사용법", "결론", "UgPhone을 다운로드하고 무료 체험 시작"),
}


def article_package(language: str) -> str:
    what_heading, ugphone_heading, conclusion_heading, cta = VALIDATION_TEXT[language]
    slug_suffix = {
        "Traditional Chinese": "tw",
        "English": "en",
        "Portuguese": "pt",
        "Spanish": "es",
        "Thai": "th",
        "Indonesian": "id",
        "Vietnamese": "vi",
        "Japanese": "ja",
        "Korean": "ko",
    }[language]
    return f"""# Title

Multilingual smoke test

## SEO Metadata

- Slug: multilingual-smoke-test-{slug_suffix}
- SEO Title: Multilingual smoke test
- Primary Keyword: smoke test
- Meta Description: This metadata exists to verify localized document labels and multilingual output without exposing internal image planning data.
- Tags: test, UgPhone
- Output Language: {language}

## Article Body

# Multilingual smoke test

Opening paragraph for the localized introduction heading.

## {what_heading}

It verifies the public document structure.

## {ugphone_heading}

Run a short session and check the result.

## {conclusion_heading}

{cta} after verification.

## Image Plan

1. Test image one
   - Alt: smoke test example one
   - Purpose: Verify parsing.
2. Test image two
   - Alt: test example two
   - Purpose: Verify parsing.
3. Test image three
   - Alt: test example three
   - Purpose: Verify parsing.
4. Test image four
   - Alt: test example four
   - Purpose: Verify parsing.
5. Test image five
   - Alt: test example five
   - Purpose: Verify parsing.
6. Test image six
   - Alt: test example six
   - Purpose: Verify parsing.
"""


def main() -> None:
    vietnamese_sample = "Hướng dẫn tiếng Việt giúp người chơi kiểm tra kết nối và phần thưởng."
    assert count_words(vietnamese_sample) == 14, count_words(vietnamese_sample)
    assert count_japanese("ゲーム攻略を確認する") == 10
    assert count_korean("게임 공략을 확인한다") == 9
    for alias, normalized in ALIASES.items():
        assert normalize_output_language(alias) == normalized
        assert normalize_validator_language(alias) == normalized

    with tempfile.TemporaryDirectory(prefix="seo-language-smoke-") as temp:
        root = Path(temp)
        for language, (normalized, introduction, conclusion, metadata_heading) in LANGUAGES.items():
            assert normalize_output_language(language) == normalized
            assert normalize_validator_language(language) == normalized
            labels = get_language_pack(language)
            expected_suffix = {
                "traditional_chinese": "tw",
                "english": "en",
                "portuguese": "pt",
                "spanish": "es",
                "thai": "th",
                "indonesian": "id",
                "vietnamese": "vi",
                "japanese": "ja",
                "korean": "ko",
            }[normalized]
            assert localized_slug("multilingual-smoke-test", language) == f"multilingual-smoke-test-{expected_suffix}"
            assert labels["introduction"] == introduction
            assert labels["conclusion"] == conclusion
            assert labels["metadata_heading"] == metadata_heading
            community_urls = {
                "english": "https://discord.gg/BABNkz9RuE",
                "portuguese": "https://discord.gg/FhSaQfq6rJ",
                "spanish": "https://discord.gg/FhSaQfq6rJ",
            }
            expected_community_url = community_urls.get(normalized, "https://discord.gg/ugphone-official")
            wrong_community_urls = {
                "https://discord.gg/BABNkz9RuE",
                "https://discord.gg/FhSaQfq6rJ",
                "https://discord.gg/ugphone-official",
            } - {expected_community_url}
            assert labels["community_url"] == expected_community_url
            assert labels["promotion_url"] == PROMOTION_URL

            package = root / f"{normalized}.md"
            docx_path = root / f"{normalized}.docx"
            markdown_path = root / f"{normalized}-public.md"
            package.write_text(article_package(language), encoding="utf-8")
            checks = validate(parse_article_package(package.read_text(encoding="utf-8")), "game-guide")
            required = {
                "output_language",
                "conclusion_heading_without_cta",
                "core_topic_section",
                "main_action_section",
                "ugphone_value_section",
                "ugphone_tutorial_or_flow",
                "cta_present",
                "slug_format",
            }
            failed = [check for check in checks if check["name"] in required and not check["passed"]]
            assert not failed, (language, failed)
            build_docx(package, docx_path, None)
            build_markdown(package, markdown_path)

            built_document = Document(docx_path)
            docx_text = "\n".join(
                [paragraph.text for paragraph in built_document.paragraphs]
                + [cell.text for table in built_document.tables for row in table.rows for cell in row.cells]
            )
            markdown_text = markdown_path.read_text(encoding="utf-8")
            assert introduction in docx_text and conclusion in docx_text and metadata_heading in docx_text
            assert f"## {introduction}" in markdown_text and f"## {conclusion}" in markdown_text
            assert f'slug: "multilingual-smoke-test-{expected_suffix}"' in markdown_text
            assert f"multilingual-smoke-test-{expected_suffix}" in docx_text, docx_text
            assert "Image Plan" not in docx_text and "Image Plan" not in markdown_text
            assert labels["promotion_line_1"] in docx_text and labels["promotion_link_text"] in docx_text
            assert labels["promotion_line_1"] in markdown_text and labels["promotion_link_text"] in markdown_text
            assert labels["community_line_1"] in docx_text and labels["community_line_2"] in docx_text
            assert labels["community_line_1"] in markdown_text and labels["community_line_2"] in markdown_text
            assert docx_text.find(labels["promotion_line_1"]) < docx_text.find(labels["community_line_1"])
            assert markdown_text.find(labels["promotion_line_1"]) < markdown_text.find(labels["community_line_1"])
            assert f'[{labels["promotion_link_text"]}]({PROMOTION_URL})' in markdown_text
            assert expected_community_url in docx_text
            assert all(url not in docx_text for url in wrong_community_urls)
            assert f"[{expected_community_url}]({expected_community_url})" in markdown_text
            assert all(url not in markdown_text for url in wrong_community_urls)

            hyperlink_targets = {
                rel.target_ref
                for rel in built_document.part.rels.values()
                if rel.is_external and rel.reltype.endswith("/hyperlink")
            }
            assert PROMOTION_URL in hyperlink_targets
            assert expected_community_url in hyperlink_targets

    print("PASS: 9 multilingual DOCX/Markdown language packs with localized UgPhone promotions and Discord invitations")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise
