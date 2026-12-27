# Security

Please report a problem privately: open the **Security** tab of this repository and choose **Report a vulnerability**. Do not put keys or private posts in a public issue.

What the kit does with your data:

- All tools read local files and send nothing, except these two.
- `publish_post.py` talks to the network you name and to no one else.
- `read_public.py` reads public posts on Bluesky and Mastodon, without an account. It refuses addresses inside your own network.
- Keys are read from the environment, never from the command line, the chat or a file, and they are not printed. A key is not sent on when a server redirects.
- Slides use a separate, temporary browser profile without network access.

The newest version gets fixes.
