import ws from 'k6/ws';
import { check, sleep } from 'k6';
import { Counter, Trend } from 'k6/metrics';

let latency = new Trend('msg_latency');
let sent = new Counter('msg_sent');
let echoed = new Counter('msg_echoed');
let errors = new Counter('ws_errors');

export let options = {
    stages: [
        { duration: '30s', target: 100 },
        { duration: '60s', target: 100 },
        { duration: '30s', target: 0 },
    ],
    thresholds: {
        'msg_latency': ['p(95)<500'],
        'ws_errors': ['count==0'],
    },
};

export default function () {
    console.log('тест запущен');
    let username = 'user_' + __VU + '_' + Date.now();
    let url = 'ws://localhost:8000/ws/' + username;

    let res = ws.connect(url, {}, function (socket) {
        socket.on('open', function () {
            let msgCount = 0;
            let sendInterval = setInterval(function () {
                if (msgCount >= 110) {
                    clearInterval(sendInterval);
                    socket.close();
                    return;
                }
                let start = Date.now();
                socket.send(JSON.stringify({
                    type: 'message',
                    text: 'Сообщени ' + msgCount + ' от ' + username,
                }));
                sent.add(1);
                msgCount++;
            }, 500);

            socket.on('message', function (data) {
                latency.add(Date.now() - start);
                echoed.add(1);
            });

            socket.on('error', function (e) {
                errors.add(1);
            });
        });
    });

    check(res, { 'connected': (r) => r && r.status === 101 });
    sleep(1);
}
