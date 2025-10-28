A simple bot for [Discuit](https://discuit.org). Automatically posts comments in enrolled communities for each newly created post.
Common use cases:
  * Community voting on post relevance
  * Emphasizing important community rules
  * Links to additional resources that may apply to all posts

## High level logic

1. Authorize with login/password provided in environment variables.
2. Fetch last N posts or until reaching a previously checked post (can load multiple pages and check duplicate posts appearing on different pages).
3. Go over fetched posts in reverse order and do the following:
  * Fetch post's community description if it was not fetched in this run yet
  * Look for bot's marker (provided via environment variables) and extract bot message if one found
  * Post a comment if a message was found
  * Save the community's enrollment status to avoid fetching the same communities in a single run
  * Save the processed post ID as the last processed one

## Config options

* `USERNAME` - bot's account username
* `PASSWORD` - bot's account password
* `CRON_SCHEDULE` - the schedule to run the bot, optional, default `* * * * *`
* `MAX_POSTS` - maximum number of posts to check in one run, optional, default 20
* `DESCRIPTION_KEYWORD` - the keyword to look for in community descriptions, optional, default `autocomment_bot`

## Examples of valid descriptions for bot opt-in

```
General community description.
autocomment_bot: A simple bot message
```

```
General community description.
autocomment_bot
A more advanced message with a closing tag.

The message can be multiline and contain _formatting_.
/autocomment_bot
More community description.
```

```
General community description.
<!--
autocomment_bot

A message for the bot that is not visible in the community description.

Multiline is also good.
-->
More community description.
```
