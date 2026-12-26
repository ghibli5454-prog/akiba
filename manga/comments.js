(() => {
  const section = document.querySelector('.manga-comments[data-issue]');
  if (!section) return;
  const issue = section.dataset.issue;
  if (!/^\d+$/.test(issue)) return;
  const button = section.querySelector('[data-load-comments]');
  const list = section.querySelector('[data-comment-list]');
  const status = section.querySelector('[data-comment-status]');
  if (!button || !list || !status) return;
  button.hidden = false;
  button.addEventListener('click', async () => {
    button.disabled = true;
    status.textContent = 'コメントを読み込み中…';
    list.hidden = true;
    list.replaceChildren();
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10000);
    try {
      const response = await fetch('https://api.github.com/repos/ghibli5454-prog/akiba/issues/' + issue + '/comments?per_page=30', {
        credentials: 'omit', cache: 'no-store', signal: controller.signal,
        headers: { Accept: 'application/vnd.github+json' }
      });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const comments = await response.json();
      if (!Array.isArray(comments)) throw new Error('Unexpected response');
      for (const comment of comments) {
        const item = document.createElement('li');
        const author = document.createElement('span');
        author.className = 'comment-author';
        author.textContent = comment.user && comment.user.login ? comment.user.login : 'ユーザー';
        const time = document.createElement('time');
        const date = new Date(comment.created_at);
        if (!Number.isNaN(date.valueOf())) {
          time.dateTime = date.toISOString();
          time.textContent = date.toLocaleString('ja-JP', { timeZone: 'Asia/Tokyo' });
        }
        const body = document.createElement('p');
        body.className = 'comment-body';
        const content = typeof comment.body === 'string' ? comment.body : '';
        body.textContent = content.length > 2000 ? content.slice(0, 2000) + '…（全文はGitHubで）' : content;
        item.append(author, time, body);
        list.append(item);
      }
      list.hidden = comments.length === 0;
      status.textContent = comments.length ? (comments.length === 30 ? '最初の30件を表示しています。全件はGitHubでご確認ください。' : comments.length + '件のコメント') : 'まだコメントがありません。最初の感想をお待ちしています！';
    } catch {
      status.textContent = 'コメントを取得できませんでした。「感想を書く」からGitHubで閲覧・投稿できます。';
    } finally {
      clearTimeout(timer);
      button.disabled = false;
      button.textContent = 'コメントを更新';
    }
  });
})();
