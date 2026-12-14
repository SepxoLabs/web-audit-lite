# Web Audit Lite

A small, free homepage check for shop owners and small teams, by
[Sepxo Labs](https://sepxolabs.com/).

Many small business websites quietly lose customers: no tap-to-call button,
no Zalo or WhatsApp link, a title Google cannot read, a page that zooms
badly on a phone. This tool checks those basics in a few seconds.

## Run it

No dependencies. Python 3.8+ only.

```bash
python3 audit.py https://your-shop.example
```

## What it checks

- HTTPS secure connection
- Homepage response time
- Page title length
- Meta description
- Mobile viewport
- Contact channels: tap-to-call, email, Zalo, WhatsApp, Messenger
- A clear call to action (buy, book, contact, quote, ...)
- Share preview tags for Facebook and Zalo

## Want the full scan?

This lite version covers the basics. The full free scanner checks 18 points
with evidence in plain Vietnamese and a repair estimate for each issue:

**https://webmatkhach.sepxolabs.com/**

## About Sepxo Labs

Sepxo Labs builds websites, chatbots and live-data tools for small
businesses. See https://sepxolabs.com/ or message Zalo +84 925 888 222.

## License

MIT. See [LICENSE](LICENSE).
