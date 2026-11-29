from concurrent.futures import ThreadPoolExecutor

from hifine.recent_folders import RecentFolders


def test_history_keeps_the_last_photo_in_each_of_ten_folders(tmp_path):
    database = tmp_path / "profile" / "recent.sqlite3"
    store = RecentFolders(database)
    assert store.photos() == [] and not database.exists()
    photos = [tmp_path / str(i) / "a.jpg" for i in range(12)]
    for photo in photos:
        store.remember(photo)
    expected = list(reversed(photos[-10:]))
    assert store.photos() == expected

    second_window = RecentFolders(database)
    newer = photos[4].with_name("b.jpg")
    second_window.remember(newer.parent / ".." / newer.parent.name / newer.name)
    expected.remove(photos[4])
    assert store.photos() == [newer, *expected]
    second_window.clear()
    assert not store.photos()


def test_two_windows_can_record_folders_at_the_same_time(tmp_path):
    database = tmp_path / "profile" / "recent.sqlite3"
    photos = [tmp_path / name / "photo.jpg" for name in ("春", "秋")]
    with ThreadPoolExecutor(max_workers=2) as pool:
        writes = [pool.submit(RecentFolders(database).remember, photo) for photo in photos]
        for write in writes:
            write.result()
    assert set(RecentFolders(database).photos()) == set(photos)
