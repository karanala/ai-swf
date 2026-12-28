// Recovery no longer needs a DOM, Chrome profile or JS event loop.
const cp=require('node:child_process'),path=require('node:path');
cp.execFileSync((process.env.TN_PYTHON || 'python3'),['-I','-B',path.join(__dirname,'python_scheduler.py')],{stdio:'inherit'});
