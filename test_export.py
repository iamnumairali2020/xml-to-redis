import json
import fakeredis
import pytest
from export import parse_xml, save_to_redis

SAMPLE_XML = """<config>
    <subdomains>
        <subdomain>http://secureline.tools.avast.com</subdomain>
        <subdomain>http://gf.tools.avast.com</subdomain>
    </subdomains>
    <cookies>
        <cookie name="dlp-avast" host="amazon">mmm_amz_dlp_777_ppc_m</cookie>
        <cookie name="dlp-avg" host="filehippo">Mmm_fhp_dlp_779_ppc_m</cookie>
    </cookies>
</config>
"""


@pytest.fixture
def xml_file(tmp_path):
    file_path = tmp_path / "test_config.xml"
    file_path.write_text(SAMPLE_XML, encoding="utf-8")
    return str(file_path)


def test_parse_xml(xml_file):
    result = parse_xml(xml_file)

    assert "subdomains" in result
    assert json.loads(result["subdomains"]) == [
        "http://secureline.tools.avast.com",
        "http://gf.tools.avast.com",
    ]
    assert result["cookie:dlp-avast:amazon"] == "mmm_amz_dlp_777_ppc_m"
    assert result["cookie:dlp-avg:filehippo"] == "Mmm_fhp_dlp_779_ppc_m"
    assert len(result) == 3


def test_save_to_redis_and_verbose_output(xml_file, capsys):
    fake_client = fakeredis.FakeRedis(decode_responses=True)
    data = parse_xml(xml_file)

    saved_keys = save_to_redis(fake_client, data, verbose=True)

    # Verify keys in Redis
    assert json.loads(fake_client.get("subdomains")) == [
        "http://secureline.tools.avast.com",
        "http://gf.tools.avast.com",
    ]
    assert fake_client.get("cookie:dlp-avast:amazon") == "mmm_amz_dlp_777_ppc_m"
    assert fake_client.get("cookie:dlp-avg:filehippo") == "Mmm_fhp_dlp_779_ppc_m"

    # Verify stdout when verbose=True
    captured = capsys.readouterr()
    printed_lines = captured.out.strip().splitlines()
    assert printed_lines == saved_keys
