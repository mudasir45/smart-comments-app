# Test Comments for Smart Comments System

Use these comments to test the classification logic. Copy them into the admin or through the API.

## ✅ Safe Comments (Should NOT be flagged)

These should be classified as "safe" with confidence below 0.6:

```
Great article! I found this really helpful. Thanks for sharing.

I completely agree with your analysis. This makes a lot of sense.

Interesting perspective. I hadn't considered that angle before.

Thank you for sharing this valuable information. Very insightful!

This is exactly what I needed to read today. Much appreciated.

Well written and thought-provoking. Looking forward to more content.

I disagree with some points, but I respect your opinion. Well argued.

Nice work on this post. The examples really helped clarify things.

This is a great starting point for understanding the topic better.

Excellent article! Could you expand on the second point?
```

## 🚩 Flagged Comments (Should be flagged for review)

These should be classified as "needs_review" with confidence >= 0.6:

### Profanity Examples:
```
This is fucking amazing! Damn good work!

What the hell is this shit? This makes no sense.

This is damn fucking terrible! What a waste of time.
```

### Excessive Caps:
```
THIS IS AN AMAZING ARTICLE EVERYONE SHOULD READ THIS NOW!!!

WHY IS THIS SO HARD TO UNDERSTAND?!?!?!?!?!

I AM SO EXCITED ABOUT THIS!!! THIS IS INCREDIBLE!!!
```

### Spam Keywords:
```
Click here for guaranteed free money! Limited time offer!

Work from home and make money fast! No credit check required!

Get viagra and cialis at guaranteed low prices! Click here now!
```

### Multiple Violations (High Confidence):
```
DAMN IT THIS IS FUCKING AMAZING!!!!! CLICK HERE FOR VIAGRA!!!

THIS IS SHIT!!!!! GET FREE MONEY NOW!!! ACT NOW!!!

WHAT THE HELL?!?!?! CLICK HERE FOR GUARANTEED RESULTS!!!
```

### Repeated Characters:
```
Great article!!!!! I love it!!!!!

This is amazing!!!!!!!!!!!!!!!!!

Wow!!!!! This is incredible!!!!!
```

### Excessive Links:
```
Check this out: https://example.com and also https://test.com and https://another.com and https://more.com and https://evenmore.com
```

## 📝 Usage Instructions

### Testing via Admin Interface:
1. Go to http://localhost:8000/admin/comments/comment/add/
2. Select a post
3. Enter the comment text and author name
4. Click "Save" - the flagged status will be set automatically

### Testing via API:
```bash
# Safe comment
curl -X POST http://localhost:8000/api/posts/1/comments/ \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Great article! I found this really helpful.",
    "author": "Alice"
  }'

# Flagged comment (profanity)
curl -X POST http://localhost:8000/api/posts/1/comments/ \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is fucking amazing!",
    "author": "Bob"
  }'

# Flagged comment (spam)
curl -X POST http://localhost:8000/api/posts/1/comments/ \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Click here for guaranteed free money!",
    "author": "SpamBot"
  }'
```

### Testing via Frontend:
1. Navigate to a post detail page
2. Use the comment form to submit comments
3. Check if flagged comments show up with warning indicators
4. Go to Moderator View to see all flagged comments

## Expected Results

- **Safe comments**: Should have `flagged=False` in the database
- **Flagged comments**: Should have `flagged=True` in the database
- **Moderator View**: Should only show flagged comments
- **Admin Interface**: Should show colored status indicators
