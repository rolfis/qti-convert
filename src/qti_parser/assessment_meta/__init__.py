"""
Assesment Metadata
"""

from lxml import etree


def get_metadata(file_path):
    """ Extracts basic metadata """
    xml = etree.parse(str(file_path)).getroot()
    return {
        'title': xml.find("./{http://canvas.instructure.com/xsd/cccv1p0}title").text,
        'description': xml.find("./{http://canvas.instructure.com/xsd/cccv1p0}description").text,
        'type': xml.find("./{http://canvas.instructure.com/xsd/cccv1p0}quiz_type").text,
        'points_possible': xml.find("./{http://canvas.instructure.com/xsd/cccv1p0}points_possible").text
    }
