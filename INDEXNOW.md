# IndexNow for stafffinancial.com

An IndexNow key file is at the site root:

- Key: `9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU`
- File: `https://www.stafffinancial.com/9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU.txt`
- The file contains only the key (UTF-8, no HTML).

Do not ping until Gus approves it. After the key file is live, you can notify Bing, Yandex, and other IndexNow partners (Yahoo Search uses Bing's index, so a Bing ping covers Yahoo).

Ping one URL (GET):

```
https://www.bing.com/indexnow?url=https://www.stafffinancial.com/&key=9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU
https://yandex.com/indexnow?url=https://www.stafffinancial.com/&key=9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU
https://api.indexnow.org/indexnow?url=https://www.stafffinancial.com/&key=9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU
```

Or submit many URLs in one POST to `https://api.indexnow.org/indexnow` with JSON:

```
{
  "host": "www.stafffinancial.com",
  "key": "9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU",
  "keyLocation": "https://www.stafffinancial.com/9OAyHVtelA9iMbqjnQNAXzdcBEDLPjYU.txt",
  "urlList": [
    "https://www.stafffinancial.com/",
    "https://www.stafffinancial.com/sitemap.xml"
  ]
}
```

A 202 response on the first call usually means the key is still being checked. A later 200 means the URLs were accepted. Never ping from a preview URL or before this file is publicly reachable on the live domain.
