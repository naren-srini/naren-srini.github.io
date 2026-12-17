import http.client,sys,threading,unittest
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BuildServer(unittest.TestCase):
    def test_real_build_serves_home_and_the_actual_404_document(self):
        self.assertTrue((ROOT/'scripts/serve_build.py').is_file(),'A task-owned portable static-build server is required')
        sys.path.insert(0,str(ROOT/'scripts'));from serve_build import BuiltSiteHandler
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(BuiltSiteHandler,directory=str(ROOT/'dist')))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            connection=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
            connection.request('GET','/');response=connection.getresponse();self.assertEqual(response.status,200);self.assertEqual(response.read(),(ROOT/'dist/index.html').read_bytes())
            connection.request('GET','/missing-qa-calibration-page/');response=connection.getresponse();self.assertEqual(response.status,404);self.assertEqual(response.read(),(ROOT/'dist/404.html').read_bytes())
            connection.request('HEAD','/missing-qa-calibration-page/');response=connection.getresponse();self.assertEqual(response.status,404);self.assertEqual(response.read(),b'')
            connection.close()
        finally:server.shutdown();server.server_close();thread.join(timeout=5);self.assertFalse(thread.is_alive())
