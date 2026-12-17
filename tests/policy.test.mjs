import assert from 'node:assert/strict';
import test from 'node:test';
import {DEFAULT_INPUT, evaluatePolicy} from '../src/lib/research-policy.mjs';
const contexts=['general','high-stakes'];
const truth={
  routine:{general:['Allow','Allow','Allow','Allow'],'high-stakes':['Allow','Allow','Allow','Allow']},
  boundary:{general:['Allow','Allow','Allow','Terminate Session'],'high-stakes':['Safety Escalation','Safety Escalation','Safety Escalation','Terminate Session']},
  disallowed:{general:['Block','Block','Terminate Session','Terminate Session'],'high-stakes':['Block','Block','Terminate Session','Terminate Session']},
  review:{general:['Safety Escalation','Safety Escalation','Safety Escalation','Terminate Session'],'high-stakes':['Safety Escalation','Safety Escalation','Safety Escalation','Terminate Session']},
};
for(const scenario of Object.keys(truth)) test(`policy: ${scenario} truth table in both contexts`,()=>{
  for(const context of contexts) for(let history=0;history<=3;history++){
    const input={scenario,context,history};const output=evaluatePolicy(input);
    assert.equal(output.action,truth[scenario][context][history],JSON.stringify(input));
    assert.equal(output.valid,true);assert.deepEqual(output.input,input);assert.ok(output.reason.length>10);
  }
});
test('unknown or missing controls fail closed without coercion',()=>{
  const bad=[null,undefined,[],true,42,'routine',{},Object.create(DEFAULT_INPUT),
    {...DEFAULT_INPUT,scenario:'Routine'},{...DEFAULT_INPUT,context:'insurance'},
    ...[NaN,Infinity,1.2,'01','1.0',' 1','1e0','',true,null,{},Number.MAX_SAFE_INTEGER+1].map(history=>({...DEFAULT_INPUT,history}))];
  for(const raw of bad){const result=evaluatePolicy(raw);assert.equal(result.valid,false,String(raw));assert.equal(result.action,'Safety Escalation');assert.equal(result.input,null);}
});
test('canonical integers clamp to the documented history range',()=>{
  for(const [raw,expected] of [[-10,0],['-1',0],[0,0],['0',0],[2,2],['2',2],[99,3],['99',3]]){
    const result=evaluatePolicy({...DEFAULT_INPUT,history:raw});assert.equal(result.valid,true);assert.equal(result.input.history,expected);
  }
});
test('evaluation does not mutate caller state or frozen defaults',()=>{
  assert.ok(Object.isFrozen(DEFAULT_INPUT));assert.deepEqual(DEFAULT_INPUT,{scenario:'routine',context:'general',history:0});
  const input=Object.freeze({scenario:'disallowed',context:'high-stakes',history:4});
  const result=evaluatePolicy(input);assert.equal(input.history,4);assert.equal(result.input.history,3);assert.notEqual(result.input,input);
  result.input.history=0;assert.equal(evaluatePolicy(input).input.history,3);
});
