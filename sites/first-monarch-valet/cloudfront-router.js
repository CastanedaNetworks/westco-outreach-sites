// CloudFront Function (viewer-request) for firstmonarchvalet.com, "firstmonarchvalet-router".
// www -> bare domain; /about -> /about/ (301); /about/ -> /about/index.html.
// Source of truth for the live function: edit here, then update + publish it with the AWS CLI.
// /review (old Bolt page, may be on printed cards or QR codes) -> his Google review link.
function handler(event) {
  var req = event.request;
  var host = req.headers.host ? req.headers.host.value : '';
  var uri = req.uri;
  var qs = Object.keys(req.querystring).map(function (k) {
    var q = req.querystring[k];
    return q.multiValue ? q.multiValue.map(function (m) { return k + '=' + m.value; }).join('&') : k + '=' + q.value;
  }).join('&');
  if (uri === '/review' || uri === '/review/') {
    return { statusCode: 302, statusDescription: 'Found',
      headers: { location: { value: 'https://maps.app.goo.gl/MWGVZ89cDf1ZteUs7?g_st=ic' } } };
  }
  if (host.indexOf('www.') === 0) {
    return { statusCode: 301, statusDescription: 'Moved Permanently',
      headers: { location: { value: 'https://' + host.slice(4) + uri + (qs ? '?' + qs : '') } } };
  }
  if (uri.endsWith('/index.html')) {
    return { statusCode: 301, statusDescription: 'Moved Permanently',
      headers: { location: { value: uri.slice(0, -10) + (qs ? '?' + qs : '') } } };
  }
  if (uri.endsWith('/')) { req.uri = uri + 'index.html'; return req; }
  var last = uri.split('/').pop();
  if (last.indexOf('.') === -1) {
    return { statusCode: 301, statusDescription: 'Moved Permanently',
      headers: { location: { value: uri + '/' + (qs ? '?' + qs : '') } } };
  }
  return req;
}
