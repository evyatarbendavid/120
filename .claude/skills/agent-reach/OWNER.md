# Notes for the owner's sessions
- Install when needed, pinned to the reviewed commit: `pip install git+https://github.com/Panniantong/Agent-Reach@af15a76c4a1debb6246e5d99cef1af0535bd56e3`
- Cloud sessions: its web reader and YouTube search were blocked here (network list, YouTube 403). Built-in tools and `open-social-link` come first.
- Do not run `agent-reach add` or `login` for Instagram, Facebook or other signed-in sites without the owner's explicit yes:
  it copies that site's login from Chrome into its own browser (CloakBrowser, made to avoid bot detection). That risks the account.
