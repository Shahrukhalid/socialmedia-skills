# Security

Please report a problem privately: open the **Security** tab of this repository and choose **Report a vulnerability**. Do not put keys or private posts in a public issue.

What the kit does with your data:

- The checker, slides, subtitles, reminders and results tools read local files and send nothing.
- Only `publish_post.py` uses the network. It talks to the network you name and to no one else.
- Keys are read from the environment, never from the command line, the chat or a file, and they are not printed. A key is not sent on when a server redirects.
- Slides use a separate, temporary browser profile.

The newest version gets fixes.
