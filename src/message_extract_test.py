"""
A very quick and naive test suite for message extraction
"""
import util

TEST_DATA = {
    None: None,
    "": None,
    "Simple description, no message": None,

    "Simple message, no closing. autocomment_bot Comment message\n\n\n": "Comment message",

    """
    Multiline test
    
    autocomment_bot: Comment message longer\nwith some line breaks  
    """: "Comment message longer\nwith some line breaks",

    """Sample description. 
    autocomment_bot 
      multiline comment line1\nmultiline comment line2
    /autocomment_bot 
    And some text after.
    """: "multiline comment line1\nmultiline comment line2",

    """Description with comment instruction that does not close. 
    <!--
    autocomment_bot comment text
    -->
    """: "comment text",

    """Description with comment and some text after 
    <!--
    autocomment_bot comment text
    -->
    Some text after the comment.
    """: "comment text",
}


def test():
    for description, expected in TEST_DATA.items():
        actual = util.bot_message_from_community_description(description)
        assert actual == expected, f"Invalid test result for\n{description}\n\nExpected: {expected}\nActual: {actual}"
    print("All tests passed!")


if __name__ == "__main__":
    test()
