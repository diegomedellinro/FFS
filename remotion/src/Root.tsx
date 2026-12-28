import React from 'react';
import {Composition} from 'remotion';
import {Edad} from './Edad';
import t from './edad.json';

export const Root: React.FC = () => (
	<Composition id="Edad" component={Edad} durationInFrames={t.n} fps={30} width={1080} height={1920} />
);
