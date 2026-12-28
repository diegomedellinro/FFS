import React from 'react';
import {Composition} from 'remotion';
import {EQUIPOS, Edad} from './Edad';

export const Root: React.FC = () => (
	<>
		<Composition id="Edad" component={Edad} defaultProps={{equipo: 'barca' as const}} durationInFrames={EQUIPOS.barca.t.n} fps={30} width={1080} height={1920} />
		<Composition id="EdadMadrid" component={Edad} defaultProps={{equipo: 'madrid' as const}} durationInFrames={EQUIPOS.madrid.t.n} fps={30} width={1080} height={1920} />
	</>
);
