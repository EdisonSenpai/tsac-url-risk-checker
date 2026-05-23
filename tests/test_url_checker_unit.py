from app.url_checker import (
    is_valid_url,
    contains_ip_address,
    count_subdomains,
    has_suspicious_keywords,
    has_suspicious_symbols,
    calculate_url_risk,
)


class TestUrlValidation:
    def test_https_url_is_valid(self):
        assert is_valid_url("https://google.com") is True

    def test_http_url_is_valid(self):
        assert is_valid_url("http://example.com") is True

    def test_url_without_scheme_is_normalized_and_valid(self):
        assert is_valid_url("google.com") is True

    def test_url_without_hostname_is_invalid(self):
        assert is_valid_url("https://") is False

    def test_empty_url_is_invalid(self):
        assert is_valid_url("") is False

    def test_ftp_url_is_invalid(self):
        assert is_valid_url("ftp://example.com") is False


class TestIpAddressDetection:
    def test_valid_ip_address_is_detected(self):
        assert contains_ip_address("192.168.1.1") is True

    def test_invalid_ip_address_is_rejected(self):
        assert contains_ip_address("999.168.1.1") is False

    def test_domain_is_not_detected_as_ip(self):
        assert contains_ip_address("google.com") is False

    def test_empty_hostname_is_not_detected_as_ip(self):
        assert contains_ip_address("") is False


class TestSubdomainCounting:
    def test_domain_without_subdomain_returns_zero(self):
        assert count_subdomains("google.com") == 0

    def test_domain_with_one_subdomain_returns_one(self):
        assert count_subdomains("mail.google.com") == 1

    def test_domain_with_three_subdomains_returns_three(self):
        assert count_subdomains("a.b.c.google.com") == 3

    def test_empty_hostname_returns_zero(self):
        assert count_subdomains("") == 0


class TestSuspiciousKeywords:
    def test_url_with_login_keyword_is_detected(self):
        result = has_suspicious_keywords("https://example.com/login")
        assert "login" in result

    def test_url_with_multiple_keywords_is_detected(self):
        result = has_suspicious_keywords(
            "https://example.com/login/verify-password"
        )

        assert "login" in result
        assert "verify" in result
        assert "password" in result

    def test_url_without_keywords_returns_empty_list(self):
        result = has_suspicious_keywords("https://google.com")
        assert result == []


class TestSuspiciousSymbols:
    def test_url_with_at_symbol_is_suspicious(self):
        assert has_suspicious_symbols("https://safe.com@evil.com") is True

    def test_url_with_encoded_symbol_is_suspicious(self):
        assert has_suspicious_symbols("https://example.com/%2Flogin") is True

    def test_normal_url_has_no_suspicious_symbols(self):
        assert has_suspicious_symbols("https://google.com/search") is False


class TestUrlRiskCalculation:
    def test_safe_url_classification(self):
        result = calculate_url_risk("https://google.com")

        assert result["classification"] == "SAFE"
        assert result["score"] <= 20
        assert result["reasons"] == []

    def test_http_url_is_at_least_suspicious(self):
        result = calculate_url_risk("http://example.com/login")

        assert result["classification"] in ["SUSPICIOUS", "DANGEROUS"]
        assert "URL does not use HTTPS" in result["reasons"]

    def test_ip_based_url_is_dangerous(self):
        result = calculate_url_risk("http://192.168.1.10/login/verify-password")

        assert result["classification"] == "DANGEROUS"
        assert result["score"] > 50
        assert "URL uses an IP address instead of a domain name" in result["reasons"]

    def test_invalid_url_is_dangerous(self):
        result = calculate_url_risk("not-a-valid-url")

        assert result["classification"] == "DANGEROUS"
        assert result["score"] == 100
        assert "Invalid URL format" in result["reasons"]

    def test_url_without_scheme_is_normalized(self):
        result = calculate_url_risk("google.com")

        assert result["normalized_url"] == "https://google.com"

    def test_long_url_increases_score(self):
        long_url = "https://example.com/" + "a" * 120
        result = calculate_url_risk(long_url)

        assert result["score"] >= 15
        assert "URL is very long" in result["reasons"]

    def test_url_with_many_subdomains_increases_score(self):
        result = calculate_url_risk("https://a.b.c.example.com")

        assert result["score"] >= 15
        assert "URL has many subdomains" in result["reasons"]

    def test_url_with_suspicious_symbols_increases_score(self):
        result = calculate_url_risk("https://safe.com@evil.com/login")

        assert result["score"] >= 15
        assert "URL contains suspicious symbols" in result["reasons"]