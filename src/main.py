from typing import Optional

from decouple import config

import api
import message_extract_test
import util

MAX_POSTS = config("MAX_POSTS", default=20, cast=int)
USERNAME = config("USERNAME")
PASSWORD = config("PASSWORD")

# we will save defined messages per community id
# so that we are not fetching the same communities multiple times in the same run,
# but we will not persist this mapping to have up-to-date message on each run
messages_cache = {}


def get_bot_message(auth: dict[str, str], community_name: str) -> Optional[str]:
    if community_name in messages_cache:
        return messages_cache[community_name]
    community = api.fetch_community(auth, community_name)
    if community:
        message = util.bot_message_from_community_description(community.get("about"))
        messages_cache[community_name] = message
        return message
    else:
        raise RuntimeError(f"Cannot fetch community {community_name}")


def process_post(auth: dict[str, str], post: dict[str, str]) -> bool:
    try:
        print(f"Processing {post.get('id')}")
        message = get_bot_message(auth, post["community_name"])
        if message:
            print(f"Posting defined message in community {post['community_name']}")
            api.comment(auth, post.get("public_id"), message)
        return True
    except RuntimeError as e:
        print(f"Failed process post: {e}")
        return False


def get_posts(auth: dict[str, str], last_post_id: Optional[str]) -> list[dict[str, str]]:
    res = []
    # we know that different pages may return same posts
    # this is a set that holds fetched post ids to prevent duplicates
    found_posts = set()
    next_param = None

    while True:
        data = api.fetch_posts(auth, next_param)

        if not data:
            print("Failed to fetch posts, stopping")
            return res

        posts = data.get("posts", [])

        if not posts:
            print("No more posts available")
            return res
        for post in posts:
            post_id = post.get("id")
            if post_id == last_post_id:
                print(f"Found previously processed post ID: {post_id}")
                return res

            if post_id in found_posts:
                print(f"Duplicate post ID: {post_id}")
                continue

            public_id = post.get("publicId")
            community_id = post.get("communityId")
            community_name = post.get("communityName")
            if not post_id or not public_id or not community_id or not community_name:
                print(f"Incomplete post info: {post_id}, {public_id}, {community_id}, {community_name}, skipping")
                continue

            found_posts.add(post_id)
            res.append({
                "id": post_id,
                "public_id": public_id,
                "community_id": community_id,
                "community_name": community_name,
            })

            if len(res) >= MAX_POSTS:
                print(f"Reached maximum posts limit: {MAX_POSTS}")
                return res

        next_param = data.get("next")
        if not next_param:
            print("Cannot find next page reference, stopping")
            return res

        print(f"Moving to the next page (fetched {len(res)} posts so far)")


def process():
    last_post_id = util.load_last_post_id()
    if last_post_id:
        print(f"Last processed post ID: {last_post_id}")
    else:
        print("No previous post ID found, processing all posts")

    auth = api.login(USERNAME, PASSWORD)
    if not auth:
        print("Exiting due to login failure")
        return

    posts = get_posts(auth, last_post_id)
    # the idea is to process posts from oldest to newest and
    # save the latest id as soon as the post is processed to
    # make sure we are not skipping something on critical failures
    posts.reverse()
    for p in posts:
        if not process_post(auth, p):
            print("Failed to process post, aborting")
            return
        util.save_last_post_id(p["id"])
    print(f"Processed all {len(posts)} posts")


if __name__ == "__main__":
    message_extract_test.test()
    process()
