- [ ] Inspect menu image source usage
- [x] Found menu uses `{{ i.image.url }}`
- [x] Verified FoodItem.image exists and generates URL like `/media/foods/...`
- [x] Discovered MEDIA_ROOT points to `backend/media`, but that folder does NOT exist on disk
- [ ] Fix MEDIA_ROOT to match where image files actually exist (frontend/media/foods) OR create/copy backend/media/foods
- [ ] Update settings.py MEDIA_ROOT if needed
- [ ] Create backend/media and ensure files are present
- [ ] Runserver and verify images load from /menu

