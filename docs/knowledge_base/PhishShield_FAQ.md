# PhishShield FAQ

This FAQ describes the workshop application and its intended limits. It is
original project documentation, not official security advice.

## What is PhishShield?

PhishShield is an educational project that helps people learn about suspicious
messages and safer online habits. Its results are advisory, can be wrong, and
are not a guarantee that a message or URL is safe or malicious.

## Does PhishShield open or check submitted links?

No. A submitted URL is treated as text only. PhishShield does not open, fetch,
resolve, preview, or scan the destination. It cannot confirm where a link leads
or whether a website is safe.

## What should I submit?

Use synthetic or public sample text for the workshop. Do not paste passwords,
one-time codes, payment details, private messages, or other sensitive
information. Remove personal details before sharing an example.

## What does a risk level mean?

A risk level is an educational estimate based on visible text patterns. It is
not proof that a message is malicious, and a low level does not mean a message
is safe. Consider the explanation and verify important requests through a
known, independently obtained official channel.

## What should I do with a suspicious message?

Do not use a link or phone number supplied in the message to verify its claim.
Contact the organization through a channel you already trust. Do not send
passwords, one-time codes, or payment information in response to an unexpected
message.

## Can PhishShield replace a security professional?

No. It is a small student workshop project for awareness and demonstration, not
an incident-response service or a substitute for professional advice.

## Is chat history permanent?

The app stores chat messages in a local SQLite database for its history view.
Hosted environments may have temporary storage, so messages may not survive a
restart or redeployment. Do not rely on PhishShield as an archive.

## What if the AI service is unavailable?

The application should display an error instead of inventing an AI answer.
Retry later, and use general caution while waiting. Never treat a missing answer
as evidence that a message or link is safe.
